# 政府採購法規 AI 檢核助手 v18.0

## 簡介

這是一個用於檢核政府採購規格書合規性的 AI 工具，基於 Streamlit 框架開發。

### 主要功能

- 🔍 **自動審查** - 依據政府採購法規自動檢核規格書
- 🚨 **資安合規** - 偵測資通安全管理法禁用廠商
- 📝 **品牌檢核** - 檢查品牌指定是否符合採購法第 26 條
- 📊 **評分報告** - 產出詳細的審查報告與改善建議
- 📄 **文件產出** - 自動產生正式規格書 (DOCX 格式)

## 架構說明

```
procurement_auditor/
├── app.py                 # 主程式入口
├── models/
│   └── data_models.py     # 資料模型 (Severity, Issue, AuditResult)
├── rules/
│   └── rule_database.py   # 規則資料庫 (品牌、檢核規則、範本)
├── analyzers/
│   └── analyzer.py        # 分析引擎 (核心檢核邏輯)
├── generators/
│   └── document.py        # 文件生成器 (Word 報告)
├── ui/
│   ├── components.py      # UI 元件
│   └── styles.py          # CSS 樣式
├── utils/
│   └── helpers.py         # 工具函數 (PDF、高亮、驗證)
├── tests/
│   └── test_analyzer.py   # 單元測試
└── requirements.txt       # 依賴套件
```

## 安裝與執行

### 1. 安裝依賴

```bash
pip install -r requirements.txt
```

### 2. 執行應用程式

```bash
streamlit run app.py
```

### 3. 執行測試

```bash
pytest tests/ -v
```

## 優化內容 (v17 → v18)

### 架構改進

| 項目 | v17 | v18 |
|------|-----|-----|
| 檔案結構 | 單檔案 (~800行) | 模組化 (8+ 檔案) |
| 狀態管理 | 散落的 session_state | 集中式 AppState |
| 型別提示 | 部分 | 完整 |
| 測試覆蓋 | 無 | 單元測試 |

### 效能優化

| 項目 | 改進 | 預估提升 |
|------|------|----------|
| 正則表達式 | 預編譯 + LRU 快取 | 30%+ |
| 規則載入 | 單例模式 + 快取 | 50%+ |
| 高亮處理 | 一次性替換 | 40%+ |

### 程式碼品質

- ✅ 完整的型別提示
- ✅ 資料類別 (dataclass) 
- ✅ 錯誤處理強化
- ✅ 輸入驗證
- ✅ 單元測試

## 規則說明

### 資安禁用廠商

依據資通安全管理法，以下廠商產品禁止使用於公務機關：

- Hikvision (海康威視)
- Dahua (大華科技)
- Huawei (華為)
- ZTE (中興通訊)
- DJI (大疆創新)
- 等...

### 品牌指定檢核

依據採購法第 26 條，規格書不得指定特定品牌，除非加註「或同等品」字樣。

### 金額門檻

| 金額 | 分類 | 說明 |
|------|------|------|
| < 15萬 | 小額採購 | 較彈性 |
| 15-150萬 | 中額採購 | 需注意品牌指定 |
| ≥ 150萬 | 公開招標 | 嚴格審查 |

## 擴充規則

可透過 YAML 檔案載入自訂規則：

```yaml
# rules.yaml
rules:
  - id: CUSTOM001
    name: 自訂規則
    pattern: "特殊關鍵字"
    severity: MEDIUM
    category: 自訂分類
    suggestion: 建議修正方式
```

## 授權

MIT License
