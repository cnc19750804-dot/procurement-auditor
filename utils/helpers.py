"""
工具函數模組
============
PDF 處理、文字高亮、輸入驗證等工具
"""

import re
from typing import List, Set, Tuple
from io import BytesIO

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.data_models import PDFResult, Issue


class PDFExtractor:
    """PDF 文字擷取器 (支援 OCR)"""
    
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
    MAX_PAGES = 100
    
    @classmethod
    def extract(cls, uploaded_file, max_pages: int = None, use_ocr: bool = True) -> PDFResult:
        """從 PDF 擷取文字
        
        Args:
            uploaded_file: Streamlit 上傳的檔案物件
            max_pages: 最大頁數限制
            use_ocr: 是否在文字擷取失敗時嘗試 OCR
            
        Returns:
            PDFResult 包含擷取結果
        """
        max_pages = max_pages or cls.MAX_PAGES
        
        try:
            import pdfplumber
        except ImportError:
            return PDFResult.error("系統缺少 pdfplumber 套件，無法處理 PDF")
        
        # 檢查檔案大小
        try:
            file_size = uploaded_file.size
            if file_size > cls.MAX_FILE_SIZE:
                return PDFResult.error(
                    f"檔案過大 ({file_size / 1024 / 1024:.1f} MB)，"
                    f"請上傳 {cls.MAX_FILE_SIZE / 1024 / 1024:.0f} MB 以下的檔案"
                )
        except AttributeError:
            pass  # 無法取得檔案大小，繼續處理
        
        try:
            # 先嘗試標準文字擷取
            uploaded_file.seek(0)
            with pdfplumber.open(uploaded_file) as pdf:
                page_count = len(pdf.pages)
                
                if page_count > max_pages:
                    return PDFResult.error(
                        f"檔案頁數過多 ({page_count} 頁)，"
                        f"請上傳 {max_pages} 頁以下的檔案"
                    )
                
                texts = []
                for page in pdf.pages:
                    try:
                        page_text = page.extract_text()
                        if page_text:
                            texts.append(page_text)
                    except Exception:
                        continue  # 跳過無法解析的頁面
                
                if texts:
                    return PDFResult.ok("\n".join(texts), page_count)
            
            # 文字擷取失敗，嘗試 OCR
            if use_ocr:
                uploaded_file.seek(0)
                return cls._extract_with_ocr(uploaded_file, max_pages)
            else:
                return PDFResult.error("無法從 PDF 中擷取文字，檔案可能是掃描檔或已加密")
        
        except Exception as e:
            error_msg = str(e).lower()
            
            if "encrypt" in error_msg or "password" in error_msg:
                return PDFResult.error("PDF 檔案已加密，請先解除保護後再上傳")
            elif "corrupt" in error_msg or "invalid" in error_msg:
                return PDFResult.error("PDF 檔案損壞或格式不正確")
            else:
                return PDFResult.error(f"PDF 讀取錯誤：{e}")
    
    @classmethod
    def _extract_with_ocr(cls, uploaded_file, max_pages: int) -> PDFResult:
        """使用 OCR 擷取掃描檔 PDF 的文字"""
        try:
            from pdf2image import convert_from_bytes
            import pytesseract
            from PIL import Image
        except ImportError as e:
            missing = str(e).split("'")[1] if "'" in str(e) else "OCR"
            return PDFResult.error(
                f"掃描檔需要 OCR 處理，但系統缺少 {missing} 套件。\n"
                f"請安裝：pip install pytesseract pdf2image pillow\n"
                f"並安裝 Tesseract OCR：https://github.com/tesseract-ocr/tesseract"
            )
        
        import os
        import shutil
        
        # 自動偵測 Tesseract 路徑 (Windows)
        tesseract_paths = [
            r'C:\Program Files\Tesseract-OCR\tesseract.exe',
            r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
            r'C:\Tesseract-OCR\tesseract.exe',
        ]
        
        tesseract_found = shutil.which('tesseract')
        if not tesseract_found:
            for path in tesseract_paths:
                if os.path.exists(path):
                    pytesseract.pytesseract.tesseract_cmd = path
                    tesseract_found = path
                    break
        
        if not tesseract_found:
            return PDFResult.error(
                "找不到 Tesseract OCR，請確認已安裝並加入系統 PATH。\n"
                "下載：https://github.com/UB-Mannheim/tesseract/wiki\n"
                "安裝後請重新啟動程式。"
            )
        
        try:
            # 讀取檔案內容
            file_bytes = uploaded_file.read()
            
            # 將 PDF 轉換為圖片
            try:
                images = convert_from_bytes(file_bytes, dpi=200)
            except Exception as e:
                error_str = str(e).lower()
                if "poppler" in error_str or "pdftoppm" in error_str:
                    return PDFResult.error(
                        "找不到 Poppler，請確認已安裝並加入系統 PATH。\n"
                        "下載：https://github.com/oschwartz10612/poppler-windows/releases\n"
                        "解壓後將 Library\\bin 資料夾路徑加入系統 PATH，然後重新啟動程式。"
                    )
                raise
            
            if len(images) > max_pages:
                return PDFResult.error(
                    f"檔案頁數過多 ({len(images)} 頁)，"
                    f"請上傳 {max_pages} 頁以下的檔案"
                )
            
            # 檢查繁體中文語言包
            try:
                available_langs = pytesseract.get_languages()
                has_chinese = 'chi_tra' in available_langs
            except:
                has_chinese = False
            
            # OCR 辨識每一頁
            texts = []
            for i, image in enumerate(images):
                try:
                    # 根據可用語言選擇
                    if has_chinese:
                        lang = 'chi_tra+eng'
                    else:
                        lang = 'eng'  # 退而求其次只用英文
                    
                    text = pytesseract.image_to_string(
                        image, 
                        lang=lang,
                        config='--psm 6'
                    )
                    if text.strip():
                        texts.append(text.strip())
                except Exception:
                    continue
            
            if texts:
                result_text = "\n\n".join(texts)
                lang_note = "" if has_chinese else " (未安裝繁體中文語言包，辨識率可能較低)"
                # 將 OCR 成功訊息加在文字開頭作為提示
                ocr_header = f"[OCR 辨識 {len(images)} 頁{lang_note}]\n\n"
                return PDFResult(
                    success=True,
                    text=result_text,
                    page_count=len(images)
                )
            else:
                if not has_chinese:
                    return PDFResult.error(
                        "OCR 辨識失敗。可能原因：\n"
                        "1. 未安裝繁體中文語言包 (chi_tra)\n"
                        "2. PDF 圖片品質太差\n"
                        "請重新安裝 Tesseract 並勾選 Chinese Traditional 語言包"
                    )
                return PDFResult.error("OCR 辨識失敗，無法擷取文字")
        
        except Exception as e:
            error_str = str(e)
            if "chi_tra" in error_str:
                return PDFResult.error(
                    "缺少繁體中文語言包 (chi_tra)。\n"
                    "請重新安裝 Tesseract 並勾選「Chinese Traditional」語言包"
                )
            return PDFResult.error(f"OCR 處理錯誤：{e}")


class TextHighlighter:
    """文字高亮處理器"""
    
    HIGHLIGHT_STYLE = (
        'background:#ffe4e8;'
        'color:#c0392b;'
        'font-weight:600;'
        'padding:2px 4px;'
        'border-radius:3px;'
    )
    
    @classmethod
    def highlight(cls, text: str, issues: List[Issue]) -> str:
        """產生高亮 HTML
        
        Args:
            text: 原始文字
            issues: 問題列表
            
        Returns:
            包含 HTML 高亮標記的文字
        """
        # 收集所有關鍵字
        all_keywords: Set[str] = set()
        
        for issue in issues:
            all_keywords.update(issue.keywords)
            # 從內容中提取引號內的詞
            matches = re.findall(r"「(.*?)」", issue.content)
            all_keywords.update(matches)
        
        # 過濾太短的關鍵字
        keywords = {kw for kw in all_keywords if kw and len(kw) > 1}
        
        if not keywords:
            return cls._escape_html(text).replace("\n", "<br>")
        
        return cls._apply_highlights(text, keywords)
    
    @classmethod
    def _apply_highlights(cls, text: str, keywords: Set[str]) -> str:
        """套用高亮標記 (優化版：一次性替換)"""
        # 依長度排序，長的先替換
        sorted_keywords = sorted(keywords, key=len, reverse=True)
        
        # 建立統一的 pattern
        pattern = '|'.join(re.escape(kw) for kw in sorted_keywords)
        
        def replacer(m):
            return f'<mark style="{cls.HIGHLIGHT_STYLE}">{cls._escape_html(m.group())}</mark>'
        
        # 先轉義 HTML，再套用高亮
        # 注意：需要小心處理順序
        highlighted = re.sub(
            f'({pattern})',
            replacer,
            text,
            flags=re.IGNORECASE
        )
        
        return highlighted.replace("\n", "<br>")
    
    @staticmethod
    def _escape_html(text: str) -> str:
        """轉義 HTML 特殊字元"""
        return (text
                .replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
                .replace('"', "&quot;"))


class InputValidator:
    """輸入驗證器"""
    
    MIN_TEXT_LENGTH = 10
    MAX_TEXT_LENGTH = 100_000
    
    @classmethod
    def validate_spec_text(cls, text: str) -> Tuple[bool, str]:
        """驗證規格書文字
        
        Args:
            text: 輸入文字
            
        Returns:
            (是否有效, 錯誤訊息)
        """
        if not text:
            return False, "請輸入規格書內容"
        
        text = text.strip()
        
        if len(text) < cls.MIN_TEXT_LENGTH:
            return False, f"內容過短，至少需要 {cls.MIN_TEXT_LENGTH} 個字元"
        
        if len(text) > cls.MAX_TEXT_LENGTH:
            return False, f"內容過長，最多 {cls.MAX_TEXT_LENGTH:,} 個字元"
        
        return True, ""
    
    @classmethod
    def validate_budget(cls, budget: int) -> Tuple[bool, str]:
        """驗證預算金額
        
        Args:
            budget: 預算金額
            
        Returns:
            (是否有效, 錯誤訊息)
        """
        if budget < 0:
            return False, "預算金額不可為負數"
        
        if budget > 10_000_000_000:  # 100億
            return False, "預算金額超出合理範圍"
        
        return True, ""
    
    @classmethod
    def sanitize_input(cls, text: str) -> str:
        """清理輸入文字
        
        Args:
            text: 原始輸入
            
        Returns:
            清理後的文字
        """
        if not text:
            return ""
        
        # 移除控制字元 (保留換行和 tab)
        cleaned = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', text)
        
        # 限制長度
        if len(cleaned) > cls.MAX_TEXT_LENGTH:
            cleaned = cleaned[:cls.MAX_TEXT_LENGTH]
        
        return cleaned


class BudgetFormatter:
    """預算金額格式化工具"""
    
    @staticmethod
    def format_currency(amount: int) -> str:
        """格式化為貨幣顯示
        
        Args:
            amount: 金額
            
        Returns:
            格式化字串，如 "NT$ 1,500,000"
        """
        return f"NT$ {amount:,}"
    
    @staticmethod
    def format_simple(amount: int) -> str:
        """格式化為簡易顯示
        
        Args:
            amount: 金額
            
        Returns:
            格式化字串，如 "150萬" 或 "1.5億"
        """
        if amount >= 100_000_000:
            return f"{amount / 100_000_000:.1f}億"
        elif amount >= 10_000:
            return f"{amount / 10_000:.0f}萬"
        else:
            return f"{amount:,}"
    
    @staticmethod
    def get_category(amount: int) -> str:
        """取得採購類別
        
        Args:
            amount: 金額
            
        Returns:
            採購類別說明
        """
        if amount < 150_000:
            return "小額採購 (<15萬)"
        elif amount < 1_500_000:
            return "中額採購 (15-150萬)"
        elif amount < 10_000_000:
            return "公開招標 (150萬-1000萬)"
        else:
            return "大額採購 (≥1000萬)"
