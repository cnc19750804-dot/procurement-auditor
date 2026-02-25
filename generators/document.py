"""
文件生成器
==========
產生 Word 審查報告與正式規格書
"""

import csv
import os
import json
from datetime import datetime
from io import BytesIO
from typing import List, Optional

# Word 文件生成
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.data_models import Severity, Issue, AuditResult, CaseInfo


class WordStyler:
    """Word 文件樣式設定器"""
    
    @staticmethod
    def set_chinese_font(doc: Document, font_name: str = "標楷體"):
        """設定中文字型"""
        style = doc.styles['Normal']
        style.font.name = 'Times New Roman'
        style.font.size = Pt(12)
        style._element.rPr.rFonts.set(qn('w:eastAsia'), font_name)
    
    @staticmethod
    def set_page_margins(doc: Document, margin_cm: float = 2.0):
        """設定頁面邊距"""
        for section in doc.sections:
            section.top_margin = Cm(margin_cm)
            section.bottom_margin = Cm(margin_cm)
            section.left_margin = Cm(margin_cm)
            section.right_margin = Cm(margin_cm)


class AuditReportGenerator:
    """審查報告生成器"""
    
    @staticmethod
    def generate(text: str, result: AuditResult) -> BytesIO:
        """生成 Word 審查報告
        
        Args:
            text: 原始規格書內容
            result: 審查結果
            
        Returns:
            BytesIO 包含 Word 文件
        """
        doc = Document()
        
        # 設定樣式
        WordStyler.set_chinese_font(doc)
        WordStyler.set_page_margins(doc)
        
        # === 標題 ===
        title = doc.add_heading('採購規格審查報告', level=0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # === 摘要資訊表格 ===
        doc.add_paragraph()
        summary = doc.add_table(rows=5, cols=2)
        summary.style = 'Table Grid'
        summary.alignment = WD_TABLE_ALIGNMENT.CENTER
        
        summary_data = [
            ("審查時間", datetime.now().strftime("%Y-%m-%d %H:%M")),
            ("預算金額", f"NT$ {result.budget:,}"),
            ("合規評分", f"{result.score} 分"),
            ("發現問題", f"{len(result.issues)} 項"),
            ("嚴重問題", f"{result.critical_count} 項"),
        ]
        
        for i, (label, value) in enumerate(summary_data):
            summary.rows[i].cells[0].text = label
            summary.rows[i].cells[1].text = value
            # 標籤欄置中
            summary.rows[i].cells[0].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # === 審查結果 ===
        doc.add_heading('一、審查結果', level=1)
        
        if not result.issues:
            p = doc.add_paragraph()
            run = p.add_run("✓ 本規格書經 AI 審查，未發現明顯違規事項。")
            run.font.color.rgb = RGBColor(0, 128, 0)
        else:
            # 依嚴重程度排序
            sorted_issues = sorted(
                result.issues,
                key=lambda x: x.severity.score_deduction,
                reverse=True
            )
            
            for i, issue in enumerate(sorted_issues, 1):
                # 問題標題
                p = doc.add_paragraph()
                run = p.add_run(f"{i}. {issue.severity.label}：{issue.category}")
                run.bold = True
                
                # 設定顏色
                color_hex = issue.severity.color.lstrip('#')
                run.font.color.rgb = RGBColor(
                    int(color_hex[0:2], 16),
                    int(color_hex[2:4], 16),
                    int(color_hex[4:6], 16)
                )
                
                # 問題內容
                doc.add_paragraph(f"   問題描述：{issue.content}")
                
                # 修正建議
                doc.add_paragraph(f"   修正建議：{issue.suggestion}")
                
                # 法規依據
                if issue.legal_basis:
                    doc.add_paragraph(f"   法規依據：{issue.legal_basis}")
                
                doc.add_paragraph()  # 空行
        
        # === 評分說明 ===
        doc.add_heading('二、評分說明', level=1)
        score_desc = doc.add_paragraph()
        
        if result.score >= 80:
            score_desc.add_run("✓ 良好：").bold = True
            score_desc.add_run("規格書整體合規性佳，建議微調後即可使用。")
        elif result.score >= 60:
            score_desc.add_run("⚠ 待改善：").bold = True
            score_desc.add_run("規格書存在若干問題，請依建議修正後再行招標。")
        else:
            score_desc.add_run("✗ 風險高：").bold = True
            score_desc.add_run("規格書存在重大問題，請全面檢視並修正。")
        
        # === 規格內容 ===
        doc.add_heading('三、規格書內容', level=1)
        
        # 用表格框住原文
        content_table = doc.add_table(rows=1, cols=1)
        content_table.style = 'Table Grid'
        cell = content_table.rows[0].cells[0]
        
        # 限制長度避免文件過大
        max_length = 8000
        display_text = text[:max_length] if len(text) > max_length else text
        if len(text) > max_length:
            display_text += f"\n\n... (內容過長，已截斷，共 {len(text):,} 字)"
        
        cell.text = display_text
        
        # === 頁尾聲明 ===
        doc.add_paragraph()
        footer = doc.add_paragraph(
            "本報告由「政府採購法規 AI 檢核助手」自動產生，僅供參考，"
            "實際採購作業請依相關法規辦理。"
        )
        footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
        footer.runs[0].font.size = Pt(10)
        footer.runs[0].font.color.rgb = RGBColor(128, 128, 128)
        
        # 輸出
        output = BytesIO()
        doc.save(output)
        output.seek(0)
        return output


class SpecificationDocGenerator:
    """正式規格書生成器"""
    
    @staticmethod
    def generate(
        content: str,
        case_info: CaseInfo,
        result: Optional[AuditResult] = None,
        required_documents: Optional[List[str]] = None,
        doc_other_text: str = ""
    ) -> BytesIO:
        """生成康寧大學正式格式的規格書 DOCX
        
        Args:
            content: 規格書內容 (已優化)
            case_info: 採購案資訊
            result: 審查結果 (可選)
            required_documents: 廠商應提供文件清單 (可選)
            doc_other_text: 其他自訂文件說明 (可選)
            
        Returns:
            BytesIO 包含 Word 文件
        """
        doc = Document()
        
        # 設定樣式
        WordStyler.set_chinese_font(doc)
        WordStyler.set_page_margins(doc)
        
        # === 標題 ===
        title = doc.add_paragraph()
        title_run = title.add_run('康寧學校財團法人康寧大學採購規格書')
        title_run.font.size = Pt(18)
        title_run.bold = True
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # === 採購案資訊 ===
        p1 = doc.add_paragraph()
        p1.add_run('採購案號：').bold = False
        p1.add_run(case_info.case_number)
        
        p2 = doc.add_paragraph()
        p2.add_run('採購名稱：').bold = False
        p2.add_run(case_info.case_name)
        
        doc.add_paragraph()
        
        # === 規格表格 ===
        table = doc.add_table(rows=1, cols=4)
        table.style = 'Table Grid'
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        
        # 設定欄寬
        widths = [Cm(1.5), Cm(10.5), Cm(1.5), Cm(1.5)]
        for row in table.rows:
            for idx, cell in enumerate(row.cells):
                cell.width = widths[idx]
        
        # 表頭
        header_cells = table.rows[0].cells
        headers = ['項目', '品　名　及　規　格', '數 量', '單位']
        for cell, header in zip(header_cells, headers):
            cell.text = header
            cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in cell.paragraphs[0].runs:
                run.bold = True
        
        # 資料列
        lines = [l.strip() for l in content.strip().split('\n') if l.strip()]
        
        if lines:
            row = table.add_row()
            row.cells[0].text = '1'
            row.cells[0].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
            
            # 品名及規格
            spec_cell = row.cells[1]
            spec_cell.text = ''
            for i, line in enumerate(lines):
                if i == 0:
                    spec_cell.paragraphs[0].add_run(line)
                else:
                    spec_cell.add_paragraph(line)
            
            row.cells[2].text = ''
            row.cells[2].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
            row.cells[3].text = ''
            row.cells[3].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        doc.add_paragraph()
        
        # === 其他事項 ===
        other_title = doc.add_paragraph()
        other_title.add_run('其他事項：')
        
        other_items = [
            '1.以上規格含同等品以上。',
            '2.廠商投標時必須檢附規格說明或型錄(影本可)供本所審核，規格部分必須用色筆逐一標示與本需求規範要求之規格功能數據及註明編號；如為型錄中未列明之功能規格，得提出任何可資證明之相關文件或手冊；原文者應翻譯成中文以利審查。未依規定辦理者，應提出適當說明。',
            f'3.交貨期自決標日起　{case_info.delivery_days}　日曆天。',
            f'4.自標的物正式驗收完成後之次日起，得標廠商需提供　{case_info.warranty_years}　年以上免費保固服務，並提供原廠保固證明書。'
        ]
        
        # 加入廠商應提供文件
        if required_documents or doc_other_text:
            doc_list = []
            if required_documents:
                for i, doc_name in enumerate(required_documents, 1):
                    doc_list.append(f"（{i}）{doc_name}")
            
            # 加入其他自訂文件
            if doc_other_text:
                other_lines = [line.strip() for line in doc_other_text.strip().split('\n') if line.strip()]
                for j, line in enumerate(other_lines, len(doc_list) + 1):
                    clean_line = line.lstrip('•·-* ')
                    doc_list.append(f"（{j}）{clean_line}")
            
            if doc_list:
                other_items.append('5.廠商交貨時應提供下列文件：')
                for doc_item in doc_list:
                    other_items.append(f'　{doc_item}')
        
        for item in other_items:
            doc.add_paragraph(item)
        
        doc.add_paragraph()
        doc.add_paragraph()
        
        # === 簽核區 ===
        # 請購單位
        unit_p = doc.add_paragraph()
        unit_p.add_run('請購單位：')
        if case_info.requesting_unit:
            unit_p.add_run(case_info.requesting_unit)
        else:
            unit_p.add_run('　　　　　　')
        
        doc.add_paragraph()
        
        # 簽章表格 (無框線)
        sign_table = doc.add_table(rows=2, cols=2)
        sign_table.autofit = True
        sign_table.columns[0].width = Cm(8)
        sign_table.columns[1].width = Cm(7)
        
        # 請購人簽章（姓名淡灰色）
        cell_00 = sign_table.rows[0].cells[0]
        p_00 = cell_00.paragraphs[0]
        p_00.add_run('請購人或計畫主持人簽章：')
        if case_info.requester_name:
            run_name = p_00.add_run(case_info.requester_name)
            run_name.font.color.rgb = RGBColor(180, 180, 180)  # 淡灰色
        
        # 聯絡電話
        cell_01 = sign_table.rows[0].cells[1]
        phone_text = f'聯絡電話：02-2632-1181 分機 {case_info.unit_phone}' if case_info.unit_phone else '聯絡電話：02-2632-1181 分機'
        cell_01.text = phone_text
        
        # 單位主管簽章（姓名淡灰色）
        cell_10 = sign_table.rows[1].cells[0]
        p_10 = cell_10.paragraphs[0]
        p_10.add_run('單位主管簽章：')
        if case_info.unit_supervisor:
            run_super = p_10.add_run(case_info.unit_supervisor)
            run_super.font.color.rgb = RGBColor(180, 180, 180)  # 淡灰色
        
        sign_table.rows[1].cells[1].text = ''
        
        # 提示文字
        hint_p = doc.add_paragraph()
        hint_run = hint_p.add_run('※ 淡灰色姓名僅供參考，請親筆簽名或蓋章')
        hint_run.font.size = Pt(8)
        hint_run.font.color.rgb = RGBColor(150, 150, 150)
        
        doc.add_paragraph()
        
        # === 法規說明 ===
        legal1 = doc.add_paragraph()
        run1 = legal1.add_run(
            '本案規格由請購人或計畫主持人設計規劃，規格內容係依政府採購法第 26 條製定。'
        )
        run1.bold = True
        run1.font.size = Pt(10)
        
        legal2 = doc.add_paragraph()
        run2 = legal2.add_run('※政府採購法第 26 條：')
        run2.bold = True
        run2.font.size = Pt(10)
        
        law_text = (
            '機關辦理公告金額以上之採購，應依功能或效益訂定招標文件。其有國際標準或國家標準者，應從其規定。'
            '機關所擬定、採用或適用之技術規格，其所標示之擬採購產品或服務之特性，諸如品質、性能、安全、尺寸、符號、術語、包裝、標誌及標示或生產程序、方法及評估之程序，在目的及效果上均不得限制競爭。'
            '招標文件不得要求或提及特定之商標或商名、專利、設計或型式、特定來源地、生產者或供應者。'
            '但無法以精確之方式說明招標要求，而已在招標文件內註明諸如「或同等品」字樣者，不在此限。'
        )
        
        law_p = doc.add_paragraph()
        law_run = law_p.add_run(law_text)
        law_run.font.size = Pt(9)
        
        output = BytesIO()
        doc.save(output)
        output.seek(0)
        return output


class AuditLogger:
    """審查紀錄管理器"""
    
    LOG_FILE = "audit_history.csv"
    
    @classmethod
    def log(cls, result: AuditResult, filename: str) -> bool:
        """寫入 CSV 審查紀錄
        
        Args:
            result: 審查結果
            filename: 檔案來源名稱
            
        Returns:
            是否成功寫入
        """
        file_exists = os.path.isfile(cls.LOG_FILE)
        
        try:
            with open(cls.LOG_FILE, mode="a", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f)
                
                if not file_exists:
                    writer.writerow([
                        "審查時間", "檔案來源", "預算金額", 
                        "合規分數", "問題數", "嚴重問題數", "文字長度"
                    ])
                
                writer.writerow([
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    filename,
                    result.budget,
                    result.score,
                    len(result.issues),
                    result.critical_count,
                    result.text_length
                ])
            return True
        except Exception as e:
            print(f"Log Error: {e}")
            return False
    
    @classmethod
    def get_history(cls, limit: int = 100) -> List[dict]:
        """讀取審查歷史紀錄
        
        Args:
            limit: 最多回傳筆數
            
        Returns:
            歷史紀錄列表
        """
        if not os.path.isfile(cls.LOG_FILE):
            return []
        
        try:
            records = []
            with open(cls.LOG_FILE, encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    records.append(row)
            
            return records[-limit:]
        except Exception:
            return []


class JSONExporter:
    """JSON 匯出器"""
    
    @staticmethod
    def export(result: AuditResult) -> str:
        """匯出審查結果為 JSON 格式
        
        Args:
            result: 審查結果
            
        Returns:
            JSON 字串
        """
        return json.dumps(result.to_dict(), ensure_ascii=False, indent=2)
