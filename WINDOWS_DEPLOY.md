# Windows 發行指南

本文件說明如何在 Windows 系統上發行「政府採購規格審查助手」。

## 方案一：直接執行 (推薦給開發者)

### 1. 安裝 Python
1. 下載 Python 3.10+ (建議 3.11)：https://www.python.org/downloads/
2. 安裝時務必勾選 **「Add Python to PATH」**

### 2. 安裝相依套件
開啟命令提示字元 (cmd) 或 PowerShell：
```batch
cd procurement_auditor
pip install -r requirements.txt
```

### 3. 執行程式
```batch
streamlit run app.py
```
瀏覽器會自動開啟 http://localhost:8501

---

## 方案二：打包成執行檔 (推薦給一般使用者)

### 步驟 1：準備環境
```batch
pip install pyinstaller
```

### 步驟 2：執行打包腳本
```batch
build_windows.bat
```

### 步驟 3：發布
打包完成後，`dist\採購規格審查助手\` 資料夾內含所有執行所需檔案。
將整個資料夾壓縮即可發布給其他人使用。

---

## 方案三：建立啟動捷徑 (最簡單)

如果只是自己使用，可以建立一個批次檔來快速啟動：

### 建立 `啟動審查助手.bat`：
```batch
@echo off
cd /d "%~dp0"
streamlit run app.py --server.headless true
pause
```

雙擊此批次檔即可啟動程式。

---

## 常見問題

### Q: 出現「無法辨識 streamlit」錯誤
A: 確認 Python Scripts 資料夾在系統 PATH 中：
```batch
set PATH=%PATH%;%USERPROFILE%\AppData\Local\Programs\Python\Python311\Scripts
```

### Q: 防火牆警告
A: Streamlit 需要開啟本機網路埠 (8501)，請允許存取。

### Q: 如何更換埠號？
A: 
```batch
streamlit run app.py --server.port 8080
```

### Q: 如何讓區域網路其他電腦存取？
A:
```batch
streamlit run app.py --server.address 0.0.0.0
```
其他電腦用 `http://你的IP:8501` 存取。

---

## 檔案結構
```
procurement_auditor/
├── app.py                 # 主程式入口
├── requirements.txt       # 相依套件
├── build_windows.bat      # Windows 打包腳本
├── 啟動審查助手.bat        # 快速啟動捷徑
├── models/                # 資料模型
├── rules/                 # 規則資料庫
├── analyzers/             # 分析引擎
├── generators/            # 報表產生器
├── ui/                    # 介面元件
├── utils/                 # 工具函式
└── tests/                 # 單元測試
```
