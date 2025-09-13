@echo off
REM 切换到 UTF-8 代码页，避免中文路径乱码
chcp 65001 >nul

REM 启动 Streamlit 应用
"C:\Program Files\Python313\python.exe" -m streamlit run "D:\文件备份\大学の学习\MealPlan\app.py"

pause
