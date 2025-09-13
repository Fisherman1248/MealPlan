import streamlit as st
import pandas as pd

# =========================
# 简单食材数据库 (每100g营养素)
# =========================
foods = {
    "土豆": {"cal": 77, "protein": 2, "fat": 0.1, "carb": 17},
    "红薯": {"cal": 86, "protein": 1.6, "fat": 0.1, "carb": 20},
    "牛肉": {"cal": 250, "protein": 26, "fat": 15, "carb": 0},
    "鸡胸肉": {"cal": 165, "protein": 31, "fat": 3.6, "carb": 0},
    "鸡蛋": {"cal": 155, "protein": 13, "fat": 11, "carb": 1.1}
}

# =========================
# 页面设置
# =========================
st.set_page_config(page_title="饮食备餐助手", layout="centered")

st.title("🥗 饮食备餐助手")
st.write("输入目标热量、餐数和食材，我来帮你算需要准备多少克。")

# =========================
# 用户输入
# =========================
target_cal = st.number_input("每日目标热量 (kcal)", 1000, 4000, 2000, step=100)
meals = st.number_input("每日餐数", 1, 6, 3)

ratio_carb = st.slider("碳水比例", 0.0, 1.0, 0.4)
ratio_protein = st.slider("蛋白质比例", 0.0, 1.0, 0.3)
ratio_fat = 1 - ratio_carb - ratio_protein

st.write(f"👉 实际比例：碳水 {ratio_carb:.1f}, 蛋白质 {ratio_protein:.1f}, 脂肪 {ratio_fat:.1f}")

selected_foods = st.multiselect("选择食材", list(foods.keys()), default=["土豆", "牛肉"])

# =========================
# 计算营养需求
# =========================
carb_g = target_cal * ratio_carb / 4
protein_g = target_cal * ratio_protein / 4
fat_g = target_cal * ratio_fat / 9

st.subheader("每日营养素目标")
st.write(f"- 碳水: {carb_g:.1f} g")
st.write(f"- 蛋白质: {protein_g:.1f} g")
st.write(f"- 脂肪: {fat_g:.1f} g")

# =========================
# 简单计算：均分到食材
# =========================
if selected_foods:
    result = []
    per_food = 1 / len(selected_foods)
    for f in selected_foods:
        food = foods[f]
        # 按蛋白+碳水大致分配，粗略估算
        weight = (protein_g * per_food / (food["protein"]/100 + 1e-5) +
                  carb_g * per_food / (food["carb"]/100 + 1e-5)) / 2
        cal = weight/100 * food["cal"]
        result.append([f, f"{weight:.0f} g", f"{cal:.0f} kcal"])

    df = pd.DataFrame(result, columns=["食材", "所需重量", "热量"])
    st.subheader("建议食材分配")
    st.table(df)

    st.subheader("每餐平均分配")
    st.write(f"👉 每餐约 {target_cal/meals:.0f} kcal")
else:
    st.warning("请选择至少一种食材！")
