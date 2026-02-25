@echo off
chcp 65001 >nul
echo ========================================
echo   政府採購規格審查助手 - Windows 打包工具
echo ========================================
echo.

:: 檢查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [錯誤] 找不到 Python，請先安裝 Python 3.10+
    echo 下載網址: https://www.python.org/downloads/
    pause
    exit /b 1
)

:: 檢查並安裝相依套件
echo [1/4] 安裝相依套件...
pip install -r requirements.txt -q
pip install pyinstaller -q

:: 建立打包用的啟動腳本
echo [2/4] 準備打包檔案...

:: 建立一個簡單的啟動器
echo import subprocess > launcher.py
echo import sys >> launcher.py
echo import os >> launcher.py
echo. >> launcher.py
echo if __name__ == "__main__": >> launcher.py
echo     os.chdir(os.path.dirname(os.path.abspath(__file__))) >> launcher.py
echo     subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py", "--server.headless", "true"]) >> launcher.py

:: 執行 PyInstaller
echo [3/4] 打包執行檔 (這可能需要幾分鐘)...
pyinstaller --name="採購規格審查助手" ^
    --add-data="models;models" ^
    --add-data="rules;rules" ^
    --add-data="analyzers;analyzers" ^
    --add-data="generators;generators" ^
    --add-data="ui;ui" ^
    --add-data="utils;utils" ^
    --add-data="app.py;." ^
    --hidden-import=streamlit ^
    --hidden-import=pdfplumber ^
    --hidden-import=docx ^
    --hidden-import=pandas ^
    --collect-all=streamlit ^
    --noconfirm ^
    launcher.py

:: 清理
echo [4/4] 清理暫存檔...
del launcher.py 2>nul
rmdir /s /q build 2>nul
del *.spec 2>nul

echo.
echo ========================================
echo 打包完成！
echo.
echo 執行檔位置: dist\採購規格審查助手\
echo 請將整個資料夾複製給使用者
echo ========================================
pause
