# OCR 掃描檔支援安裝指南

本程式支援處理掃描檔 PDF（圖片型 PDF），但需要額外安裝 OCR 元件。

## 快速安裝步驟

### 步驟 1：安裝 Python 套件

```batch
pip install pytesseract pdf2image pillow
```

### 步驟 2：安裝 Tesseract OCR

1. 下載安裝程式：
   https://github.com/UB-Mannheim/tesseract/wiki
   
2. 執行安裝，**重要設定**：
   - 安裝路徑建議：`C:\Program Files\Tesseract-OCR`
   - 勾選「Additional language data」
   - 展開後勾選「Chinese Traditional」(繁體中文)

3. 設定環境變數：
   - 開啟「系統內容」→「進階」→「環境變數」
   - 在「Path」中新增：`C:\Program Files\Tesseract-OCR`

### 步驟 3：安裝 Poppler

1. 下載最新版本：
   https://github.com/oschwartz10612/poppler-windows/releases

2. 解壓縮到固定位置，例如：`C:\poppler`

3. 設定環境變數：
   - 在「Path」中新增：`C:\poppler\Library\bin`

### 步驟 4：重新啟動

關閉所有命令視窗，重新開啟後執行程式。

---

## 驗證安裝

開啟命令提示字元，執行：

```batch
tesseract --version
```

應顯示類似：
```
tesseract v5.3.0
 leptonica-1.82.0
  ...
```

---

## 常見問題

### Q: 出現「tesseract is not installed」錯誤
A: 確認 Tesseract 已安裝且路徑已加入 PATH。

### Q: 出現「Unable to get page count. Is poppler installed?」錯誤
A: 確認 Poppler 已安裝且 bin 路徑已加入 PATH。

### Q: OCR 辨識結果很差
A: 
1. 確認已安裝繁體中文語言包
2. 原始 PDF 掃描品質太差時會影響辨識率
3. 可嘗試提高 PDF 解析度重新掃描

### Q: 處理速度很慢
A: OCR 需要將 PDF 轉為圖片後逐頁辨識，大型檔案會較慢，請耐心等候。

---

## 不安裝 OCR 的替代方案

如果不想安裝 OCR，可以：

1. **使用 Adobe Acrobat** 將掃描檔 PDF 轉換為可選取文字的 PDF
2. **使用 Word** 開啟 PDF，會自動 OCR 轉換
3. **手動複製貼上** 規格書內容到程式中

---

## 技術說明

- Tesseract OCR：Google 開發的開源 OCR 引擎
- Poppler：PDF 轉圖片工具
- pdf2image：Python 的 Poppler 封裝
- pytesseract：Python 的 Tesseract 封裝
