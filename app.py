import streamlit as st
import pandas as pd

# =========================
# 简单食材数据库 (每100g营养素)
# =========================
BASE_FOODS = {
    "土豆": {"cal": 77, "protein": 2, "fat": 0.1, "carb": 17},
    "红薯": {"cal": 86, "protein": 1.6, "fat": 0.1, "carb": 20},
    "牛肉": {"cal": 250, "protein": 26, "fat": 15, "carb": 0},
    "鸡胸肉": {"cal": 165, "protein": 31, "fat": 3.6, "carb": 0},
    "鸡蛋": {"cal": 155, "protein": 13, "fat": 11, "carb": 1.1}
}
if "foods" not in st.session_state:
    st.session_state.foods = BASE_FOODS.copy()


# =========================
# 页面设置
# =========================
st.set_page_config(page_title="饮食备餐助手", layout="centered")

st.title("🥗 饮食备餐助手")
st.write("输入目标热量、餐数和食材，我来帮你算需要准备多少克。")

# =========================
# 用户输入
# =========================
target_cal = st.number_input("每餐目标热量 (kcal)", 0, 4000, 1200, step=50)
meals = st.number_input("每日餐数", 1, 6, 3)

ratio_carb = st.slider("碳水比例", 0.0, 1.0, 0.4)
ratio_protein = st.slider("蛋白质比例", 0.0, 1.0, 0.4)
ratio_fat = 1 - ratio_carb - ratio_protein

st.write(f"👉 实际比例：碳水 {ratio_carb * 100:.1f}%, 蛋白质 {ratio_protein * 100:.1f}%, 脂肪 {ratio_fat * 100:.1f}%")


# =========================
# 计算营养需求
# =========================
total_calories = target_cal * meals
carb_g = total_calories * ratio_carb / 4
protein_g = total_calories * ratio_protein / 4
fat_g = total_calories * ratio_fat / 9

st.subheader("🍅本次备餐营养分布")
st.write(f"本次备餐总热量: {total_calories}")
st.write(f"- 碳水: {carb_g:.1f} g")
st.write(f"- 蛋白质: {protein_g:.1f} g")
st.write(f"- 脂肪: {fat_g:.1f} g")

# =========================
# 我的已有食材（可搜索/自定义）与数量
# =========================
st.subheader("📦 我的已有食材")

# 用 session_state 保存“库存清单”
if "pantry" not in st.session_state:
    st.session_state.pantry = pd.DataFrame(
        columns=["食材", "数量(个)", "每个净重(g)", "可用总克数(g)"]
    )

with st.expander("➕ 添加到已有食材清单", expanded=False):

    # 1) 先准备 options 和默认 index（支持 pending_choice）
    options = list(st.session_state.foods.keys()) + ["自定义…"]
    # 若上一帧设置了 pending_choice，则作为本帧默认值
    pending = st.session_state.pop("pending_choice", None)
    if pending in options:
        default_index = options.index(pending)
    else:
        # 没有 pending 就回落到第一次 or 现有 food_choice
        default_index = options.index(
            st.session_state.get("food_choice", options[0])
        )

    # 2) 下拉选择（不要在本帧再直接改 st.session_state.food_choice）
    name_choice = st.selectbox(
        "搜索/选择食材（或选“自定义…”）",
        options=options,
        index=default_index,
        key="food_choice"
    )

    # 3) 自定义录入
    col1, col2 = st.columns([1, 1])
    with col2:
        if name_choice == "自定义…":
            custom_name = st.text_input("自定义食材名", "")
            c1, c2, c3, c4 = st.columns(4)
            with c1:
                cal_cus_input = st.number_input("热量/100g", 0.0, 1000.0, 100.0, step=1.0)
            with c2:
                pro_cus_input = st.number_input("蛋白/100g", 0.0, 100.0, 10.0, step=0.1)
            with c3:
                fat_cus_input = st.number_input("脂肪/100g", 0.0, 100.0, 5.0, step=0.1)
            with c4:
                carb_cus_input = st.number_input("碳水/100g", 0.0, 100.0, 10.0, step=0.1)

            add_custom = st.button("添加自定义食材到数据库")
            if add_custom:
                cname = custom_name.strip()
                if not cname:
                    st.warning("请先填写自定义食材名。")
                else:
                    # 写入会话数据库
                    st.session_state.foods[cname] = {
                        "cal": cal_cus_input,
                        "protein": pro_cus_input,
                        "fat": fat_cus_input,
                        "carb": carb_cus_input
                    }
                    st.success(f"已添加自定义食材：{cname}")
                    # 不直接改 food_choice：用 pending_choice + rerun
                    st.session_state.pending_choice = cname
                    st.rerun()

    # 4) 数量与净重 + 加入清单
    u1, u2, u3 = st.columns([1, 1, 1])
    with u1:
        units = st.number_input("数量(个/份)", 0, 999, 1)
    with u2:
        grams_per_unit = st.number_input("每个净重(g)", 0, 5000, 100)
    with u3:
        add_to_pantry = st.button("加入清单")

    if add_to_pantry:
        final_name = st.session_state.food_choice
        if final_name == "自定义…":
            st.warning("请先完成自定义食材的添加。")
        elif final_name not in st.session_state.foods:
            st.warning("该食材不在数据库中。")
        else:
            total_g = units * grams_per_unit
            new_row = {
                "食材": final_name,
                "数量(个)": units,
                "每个净重(g)": grams_per_unit,
                "可用总克数(g)": total_g
            }
            st.session_state.pantry = pd.concat(
                [st.session_state.pantry, pd.DataFrame([new_row])],
                ignore_index=True
            )
            st.success(f"已加入：{final_name} x {units}（共 {total_g} g）")

# 展示并允许编辑/删除库存
if not st.session_state.pantry.empty:
    st.caption("可在下表直接编辑条目或删除行。")
    edited = st.data_editor(
        st.session_state.pantry,
        num_rows="dynamic",
        use_container_width=True,
        hide_index=True,
        column_config={
            "食材": st.column_config.TextColumn(disabled=False),
            "数量(个)": st.column_config.NumberColumn(step=1, min_value=0),
            "每个净重(g)": st.column_config.NumberColumn(step=10, min_value=0),
            "可用总克数(g)": st.column_config.NumberColumn(step=10, min_value=0)
        }
    )
    st.session_state.pantry = edited
else:
    st.info("先在上方添加你的已有食材和数量吧～")

# =========================
# 基于已有食材的分配（不超过可用克数）
# =========================
st.subheader("📋 建议使用克数（基于目标宏量 & 可用库存）")

if not st.session_state.pantry.empty:
    # 计算每种食材的“蛋白+碳水密度”（g/100g）用于启发式分配
    rows = []
    for _, r in st.session_state.pantry.iterrows():
        name = str(r["食材"])
        if name not in st.session_state.foods:
            # 若表里有未登记的食材，给出提示并跳过
            st.warning(f"“{name}” 不在数据库中，请在上方通过自定义添加营养信息。")
            continue
        info = st.session_state.foods[name]
        dens_pc = (info["protein"] + info["carb"])  # 每100g的(蛋白+碳水)
        avail_g = float(r.get("可用总克数(g)", 0)) or 0.0
        rows.append({
            "name": name,
            "avail_g": max(0.0, avail_g),
            "cal100": info["cal"],
            "p100": info["protein"],
            "f100": info["fat"],
            "c100": info["carb"],
            "pc100": dens_pc
        })

    if not rows:
        st.info("清单里暂时没有可分配的有效食材。")
    else:
        # 分两步启发式：先按“蛋白+碳水密度”分配，再按可用量截断
        dfp = pd.DataFrame(rows)

        # 避免全零密度
        if (dfp["pc100"] <= 0).all():
            # 如果全是纯脂或全零，就按热量密度来平分
            weights = pd.Series(1.0, index=dfp.index)
        else:
            weights = dfp["pc100"].clip(lower=0)

        weights = weights / weights.sum()
        # 初步建议克数（总克数由蛋白+碳水目标近似反推）
        # 将蛋白+碳水目标转为“等效克数”，用各自密度反推
        target_pc_g = carb_g + protein_g  # 需要的碳水+蛋白（克）
        # 每100g 含 pc100 克 -> 需要的总克 ~ target_pc_g / (加权平均 pc/100g) * 100
        mean_pc_per100 = (weights * dfp["pc100"]).sum()
        if mean_pc_per100 <= 0:
            total_need_g = 0.0
        else:
            total_need_g = target_pc_g / (mean_pc_per100 / 100.0)

        suggest_g = (weights * total_need_g).fillna(0.0)

        # 不能超过可用量
        suggest_g = suggest_g.clip(upper=dfp["avail_g"])

        # 若仍不足以满足目标，可视为“缺口”，这里只做提示不强行再分配
        used_pc = (suggest_g * dfp["pc100"] / 100.0).sum()
        deficit_pc = max(0.0, target_pc_g - used_pc)

        # 计算对应热量（含脂肪）
        cal_used = (suggest_g / 100.0 * dfp["cal100"]).round(0)

        out = pd.DataFrame({
            "食材": dfp["name"],
            "可用总克数(g)": dfp["avail_g"].round(0),
            "建议使用(g)": suggest_g.round(0),
            "对应热量(kcal)": cal_used
        })

        st.dataframe(out, use_container_width=True, hide_index=True)

        # 汇总与提示
        total_used_cal = int(cal_used.sum())
        st.write(f"✅ 预计使用热量合计：**{total_used_cal} kcal**")
        if deficit_pc > 1:
            st.info(
                f"当前库存用于碳水+蛋白仍有约 **{deficit_pc:.0f} g** 的缺口。"
                " 可以：① 增加高蛋白/高碳水食材；② 放宽目标比例；③ 增加脂肪类以补热量（但宏比例会变化）。"
            )

        # 每餐均分提示（按实际可用建议）
        if meals > 0:
            st.caption(f"每餐约 **{total_used_cal / meals:.0f} kcal**（按建议使用量计算）")
else:
    st.info("先在上方添加你的已有食材和数量吧～")




# =========================
# 基于已有食材清单的分配（不超过可用克数）
# =========================
st.subheader("🥣 建议食材分配（按蛋白+碳水密度启发式）")

if "pantry" not in st.session_state or st.session_state.pantry.empty:
    st.info("先在上方添加你的已有食材和数量吧～")
else:
    rows = []
    for _, r in st.session_state.pantry.iterrows():
        name = str(r["食材"])
        if name not in st.session_state.foods:
            st.warning(f"“{name}” 不在数据库中，请先到上方添加或修正营养信息。")
            continue
        info = st.session_state.foods[name]
        rows.append({
            "name": name,
            "avail_g": float(r.get("可用总克数(g)", 0)) or 0.0,
            "cal100": float(info["cal"]),
            "p100": float(info["protein"]),
            "f100": float(info["fat"]),
            "c100": float(info["carb"]),
            "pc100": float(info["protein"]) + float(info["carb"])
        })

    if not rows:
        st.info("清单里暂时没有可分配的有效食材。")
    else:
        dfp = pd.DataFrame(rows)

        # 权重：默认按(蛋白+碳水)密度，若全为0则均分
        if (dfp["pc100"] <= 0).all():
            weights = pd.Series(1.0, index=dfp.index)
        else:
            weights = dfp["pc100"].clip(lower=0)
        weights = weights / weights.sum()

        # 目标：优先满足 碳水+蛋白（克）
        target_pc_g = carb_g + protein_g
        mean_pc_per100 = (weights * dfp["pc100"]).sum()
        total_need_g = target_pc_g / (mean_pc_per100 / 100.0) if mean_pc_per100 > 0 else 0.0

        # 初步建议克数，并截断到可用量
        suggest_g = (weights * total_need_g).fillna(0.0)
        suggest_g = suggest_g.clip(upper=dfp["avail_g"])

        # 计算对应营养与热量
        used_p = (suggest_g * dfp["p100"] / 100.0)
        used_c = (suggest_g * dfp["c100"] / 100.0)
        used_f = (suggest_g * dfp["f100"] / 100.0)
        used_cal = (suggest_g * dfp["cal100"] / 100.0)

        out = pd.DataFrame({
            "食材": dfp["name"],
            "可用总克数(g)": dfp["avail_g"].round(0),
            "建议使用(g)": suggest_g.round(0),
            "蛋白(g)": used_p.round(1),
            "碳水(g)": used_c.round(1),
            "脂肪(g)": used_f.round(1),
            "对应热量(kcal)": used_cal.round(0)
        })

        st.dataframe(out, use_container_width=True, hide_index=True)

        # 汇总
        total_used_cal = float(used_cal.sum())
        total_used_p = float(used_p.sum())
        total_used_c = float(used_c.sum())
        total_used_f = float(used_f.sum())

        st.write(
            f"✅ 预计使用热量合计：**{total_used_cal:.0f} kcal**  "
            f"(蛋白 **{total_used_p:.0f} g** / 碳水 **{total_used_c:.0f} g** / 脂肪 **{total_used_f:.0f} g**)"
        )

        # 缺口提示（与目标对比）
        def_fmt = lambda x: f"{x:.0f}"
        gap_p = max(0.0, protein_g - total_used_p)
        gap_c = max(0.0, carb_g - total_used_c)
        gap_f = max(0.0, fat_g - total_used_f)
        if gap_p > 1 or gap_c > 1 or gap_f > 1:
            st.info(
                "与目标相比的缺口："
                f" 蛋白 ~{def_fmt(gap_p)} g，碳水 ~{def_fmt(gap_c)} g，脂肪 ~{def_fmt(gap_f)} g。"
                " 可增加相应食材或调整宏比例。"
            )

        # 每餐平均（按建议用量计算）
        if meals > 0:
            st.subheader("每餐平均分配")
            st.write(f"👉 每餐约 **{total_used_cal / meals:.0f} kcal**")

