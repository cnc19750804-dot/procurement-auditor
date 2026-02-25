"""
請購單位說明單產生器模組
========================
產生康寧大學 15 萬元以上請購案申請單位說明單
"""

from datetime import datetime
from typing import Dict, Any, Optional, List
from docx import Document
from docx.shared import Pt, Inches, Cm, Twips, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import io


def set_cell_border(cell, **kwargs):
    """設定儲存格邊框"""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = OxmlElement('w:tcBorders')
    for edge in ['top', 'left', 'bottom', 'right']:
        edge_data = kwargs.get(edge)
        if edge_data:
            tag = 'w:{}'.format(edge)
            element = OxmlElement(tag)
            element.set(qn('w:val'), edge_data.get('val', 'single'))
            element.set(qn('w:sz'), str(edge_data.get('sz', 4)))
            element.set(qn('w:color'), edge_data.get('color', '000000'))
            tcBorders.append(element)
    tcPr.append(tcBorders)


class RequisitionFormGenerator:
    """請購單位說明單產生器"""
    
    @classmethod
    def generate(cls, form_data: Dict[str, Any]) -> bytes:
        """
        產生請購單位說明單 Word 文件
        """
        doc = Document()
        
        # 設定頁面
        for section in doc.sections:
            section.top_margin = Cm(1.5)
            section.bottom_margin = Cm(1.5)
            section.left_margin = Cm(2)
            section.right_margin = Cm(2)
        
        # 標題
        title = doc.add_paragraph()
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = title.add_run("康寧學校財團法人康寧大學")
        run.bold = True
        run.font.size = Pt(16)
        run.font.name = '標楷體'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '標楷體')
        
        subtitle = doc.add_paragraph()
        subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = subtitle.add_run("15萬元以上請購案申請單位說明單")
        run.bold = True
        run.font.size = Pt(14)
        run.font.name = '標楷體'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '標楷體')
        
        # 注意事項
        note1 = doc.add_paragraph()
        run = note1.add_run("※請款動支申請單附件：請上傳各請購單位承辦人及請購單位主管完成用印+日期之掃瞄檔")
        run.font.size = Pt(9)
        run.font.name = '標楷體'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '標楷體')
        
        note2 = doc.add_paragraph()
        run = note2.add_run("※請確認規格書內容，以利填寫政府採購網回報填寫採購案決標內容。")
        run.font.size = Pt(9)
        run.font.name = '標楷體'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '標楷體')
        
        # 採購案號
        case_no_para = doc.add_paragraph()
        run = case_no_para.add_run(f"採購案號：{form_data.get('case_number', '　　　　　　　　　　')}")
        run.bold = True
        run.font.size = Pt(11)
        run.font.name = '標楷體'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '標楷體')
        
        # 建立主表格（新增請購單位資訊列）
        table = doc.add_table(rows=14, cols=3)
        table.style = 'Table Grid'
        table.autofit = False
        
        # 設定欄寬
        for row in table.rows:
            row.cells[0].width = Cm(2.5)
            row.cells[1].width = Cm(11)
            row.cells[2].width = Cm(2)
        
        # 定義表格內容
        border_style = {'val': 'single', 'sz': 4, 'color': '000000'}
        
        # 取得請購單位資訊
        requesting_unit = form_data.get('requesting_unit', '')
        requester_name = form_data.get('requester_name', '')
        unit_supervisor = form_data.get('unit_supervisor', '')
        unit_phone = form_data.get('unit_phone', '')
        requester_phone = form_data.get('requester_phone', '')
        budget = form_data.get('budget', 0)
        funding_source = form_data.get('funding_source', '校內款')
        
        # 格式化預算金額
        if isinstance(budget, (int, float)) and budget > 0:
            budget_str = f"NT$ {int(budget):,} 元"
        else:
            budget_str = ""
        
        rows_content = [
            ("請購單位", requesting_unit, ""),
            ("請購人/\n計畫主持人", f"{requester_name}　　分機：{requester_phone}" if requester_phone else requester_name, ""),
            ("單位主管", unit_supervisor, ""),
            ("聯絡分機", unit_phone, ""),
            ("採購名稱", form_data.get('case_name', ''), ""),
            ("預算金額", f"{budget_str}　（經費來源：{funding_source}）", ""),
            ("交貨地點", form_data.get('delivery_location', ''), ""),
            ("需求說明", form_data.get('requirement_desc', '詳如規格書'), ""),
            ("交貨（工）期", f"自決標日起（含當天）{form_data.get('delivery_days', '30')} {form_data.get('delivery_type', '日曆天')}", ""),
            ("保固期限", f"自驗收合格之日起，保固 {form_data.get('warranty_years', '1')} 年", ""),
            ("廠商資格\n（請勾選）", cls._format_vendor_qualifications(form_data.get('vendor_qualifications', [])), ""),
            ("後續擴充", cls._format_yes_no(form_data.get('need_expansion', False), form_data.get('expansion_desc', '')), ""),
            ("現場勘查", cls._format_site_visit(form_data), ""),
            ("保證金", cls._format_all_bonds(form_data), ""),
        ]
        
        # 填入表格
        for i, (item, content, note) in enumerate(rows_content):
            # 項目欄
            cell0 = table.rows[i].cells[0]
            cell0.text = ""
            cell0.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            p = cell0.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(item)
            run.bold = True
            run.font.size = Pt(10)
            run.font.name = '標楷體'
            run._element.rPr.rFonts.set(qn('w:eastAsia'), '標楷體')
            
            # 內容欄
            cell1 = table.rows[i].cells[1]
            cell1.text = ""
            p = cell1.paragraphs[0]
            run = p.add_run(content)
            run.font.size = Pt(10)
            run.font.name = '標楷體'
            run._element.rPr.rFonts.set(qn('w:eastAsia'), '標楷體')
            
            # 備考欄
            cell2 = table.rows[i].cells[2]
            cell2.text = ""
            cell2.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            p = cell2.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            if i == 0:
                run = p.add_run("備考")
                run.bold = True
            run.font.size = Pt(9)
            run.font.name = '標楷體'
            run._element.rPr.rFonts.set(qn('w:eastAsia'), '標楷體')
        
        # 簽章欄
        doc.add_paragraph()
        
        sign_table = doc.add_table(rows=2, cols=2)
        sign_table.autofit = False
        sign_table.columns[0].width = Cm(8)
        sign_table.columns[1].width = Cm(8)
        
        # 第一列：承辦人與主管（姓名用淡灰色提示需手寫）
        cell_left = sign_table.rows[0].cells[0]
        p = cell_left.paragraphs[0]
        run = p.add_run("請購單位承辦人：")
        run.font.size = Pt(11)
        run.font.name = '標楷體'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '標楷體')
        # 姓名用淡灰色
        if requester_name:
            run_name = p.add_run(requester_name)
            run_name.font.size = Pt(11)
            run_name.font.name = '標楷體'
            run_name._element.rPr.rFonts.set(qn('w:eastAsia'), '標楷體')
            run_name.font.color.rgb = RGBColor(180, 180, 180)  # 淡灰色
        else:
            run_blank = p.add_run('　　　　　　')
            run_blank.font.size = Pt(11)
        
        cell_right = sign_table.rows[0].cells[1]
        p = cell_right.paragraphs[0]
        run = p.add_run("請購單位主管：")
        run.font.size = Pt(11)
        run.font.name = '標楷體'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '標楷體')
        # 姓名用淡灰色
        if unit_supervisor:
            run_name = p.add_run(unit_supervisor)
            run_name.font.size = Pt(11)
            run_name.font.name = '標楷體'
            run_name._element.rPr.rFonts.set(qn('w:eastAsia'), '標楷體')
            run_name.font.color.rgb = RGBColor(180, 180, 180)  # 淡灰色
        else:
            run_blank = p.add_run('　　　　　　')
            run_blank.font.size = Pt(11)
        
        # 第二列：日期
        cell_left2 = sign_table.rows[1].cells[0]
        p = cell_left2.paragraphs[0]
        run = p.add_run("日期：　　年　　月　　日")
        run.font.size = Pt(11)
        run.font.name = '標楷體'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '標楷體')
        
        cell_right2 = sign_table.rows[1].cells[1]
        p = cell_right2.paragraphs[0]
        run = p.add_run("日期：　　年　　月　　日")
        run.font.size = Pt(11)
        run.font.name = '標楷體'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '標楷體')
        
        # 提示文字
        doc.add_paragraph()
        hint = doc.add_paragraph()
        run = hint.add_run("※ 淡灰色姓名僅供參考，請親筆簽名或蓋章")
        run.font.size = Pt(8)
        run.font.name = '標楷體'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '標楷體')
        run.font.color.rgb = RGBColor(150, 150, 150)
        
        # 法規說明
        doc.add_paragraph()
        legal = doc.add_paragraph()
        run = legal.add_run("本案規格由請購人或計畫主持人設計規劃，規格內容係依政府採購法第26條製定。")
        run.font.size = Pt(9)
        run.font.name = '標楷體'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '標楷體')
        
        # 適用說明
        doc.add_paragraph()
        apply_note = doc.add_paragraph()
        run = apply_note.add_run("※此表單適用於壹拾伍萬元（含）以上之請購案。")
        run.bold = True
        run.font.size = Pt(10)
        run.font.name = '標楷體'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '標楷體')
        
        # 儲存到記憶體
        buffer = io.BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        return buffer.getvalue()
    
    @staticmethod
    def _format_vendor_qualifications(quals: List[str]) -> str:
        """格式化廠商資格"""
        if not quals:
            return "■ 廠商登記或設立之證明\n■ 廠商信用之證明"
        
        result = []
        for q in quals:
            result.append(f"■ {q}")
        return "\n".join(result)
    
    @staticmethod
    def _format_yes_no(need: bool, desc: str = "") -> str:
        """格式化是否需要"""
        if not need:
            return "■ 不需要"
        else:
            if desc:
                return f"■ 需要\n{desc}"
            return "■ 需要"
    
    @staticmethod
    def _format_site_visit(form_data: Dict) -> str:
        """格式化現場勘查"""
        need = form_data.get('need_site_visit', False)
        if not need:
            return "■ 不需要"
        else:
            contact = form_data.get('site_contact', '')
            phone = form_data.get('site_phone', '')
            return f"■ 需要\n聯絡人：{contact}　電話：{phone}"
    
    @staticmethod
    def _format_performance_bond(form_data: Dict) -> str:
        """格式化履約保證金"""
        percent = form_data.get('performance_bond_percent', '')
        if not percent:
            reason = form_data.get('no_bond_reason', '勞務採購')
            return f"■ 無需繳納\n理由：{reason}"
        else:
            reason = form_data.get('performance_bond_reason', '確保履約品質')
            return f"■ 需繳納：{percent}%\n理由：{reason}"
    
    @staticmethod
    def _format_all_bonds(form_data: Dict) -> str:
        """格式化所有保證金"""
        lines = []
        
        # 押標金
        bid_bond = form_data.get('bid_bond_percent', 5)
        if bid_bond and int(bid_bond) > 0:
            lines.append(f"押標金：{bid_bond}%")
        else:
            lines.append("押標金：免繳")
        
        # 履約保證金
        perf_bond = form_data.get('performance_bond_percent', '')
        if perf_bond:
            lines.append(f"履約保證金：{perf_bond}%")
        else:
            no_reason = form_data.get('no_bond_reason', '未達公告金額')
            lines.append(f"履約保證金：免繳（{no_reason}）")
        
        # 保固保證金
        warranty_bond = form_data.get('warranty_bond_percent', 3)
        if warranty_bond and int(warranty_bond) > 0:
            lines.append(f"保固保證金：{warranty_bond}%")
        else:
            lines.append("保固保證金：免繳")
        
        return "\n".join(lines)


class SpecificationFormGenerator:
    """規格書表單產生器"""
    
    @classmethod
    def generate(cls, form_data: Dict[str, Any], spec_items: list) -> bytes:
        """
        產生規格書 Word 文件
        
        Args:
            form_data: 表單資料
            spec_items: 規格項目列表
        
        Returns:
            Word 文件的 bytes
        """
        doc = Document()
        
        # 設定頁面
        for section in doc.sections:
            section.top_margin = Cm(2)
            section.bottom_margin = Cm(2)
            section.left_margin = Cm(2.5)
            section.right_margin = Cm(2.5)
        
        # 標題
        title = doc.add_paragraph()
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = title.add_run("康寧學校財團法人康寧大學採購規格書")
        run.bold = True
        run.font.size = Pt(16)
        run.font.name = '標楷體'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '標楷體')
        
        # 注意事項
        note = doc.add_paragraph()
        run = note.add_run("※請款動支申請單附件：請上傳各請購單位承辦人及請購單位主管完成用印+日期之掃瞄檔")
        run.font.size = Pt(10)
        run.font.name = '標楷體'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '標楷體')
        
        # 採購案號與名稱
        info = doc.add_paragraph()
        run = info.add_run(f"採購案號：{form_data.get('case_number', '　　　　　　')}")
        run.bold = True
        run.font.size = Pt(12)
        run.font.name = '標楷體'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '標楷體')
        
        name = doc.add_paragraph()
        run = name.add_run(f"採購名稱：{form_data.get('case_name', '　　　　　　')}")
        run.bold = True
        run.font.size = Pt(12)
        run.font.name = '標楷體'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '標楷體')
        
        # 規格表
        table = doc.add_table(rows=len(spec_items) + 1, cols=4)
        table.style = 'Table Grid'
        
        # 表頭
        headers = ['項目', '品名及規格', '數量', '單位']
        for idx, header in enumerate(headers):
            cell = table.rows[0].cells[idx]
            cell.text = ""
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(header)
            run.bold = True
            run.font.size = Pt(11)
            run.font.name = '標楷體'
            run._element.rPr.rFonts.set(qn('w:eastAsia'), '標楷體')
        
        # 規格內容
        for i, item in enumerate(spec_items, 1):
            row = table.rows[i]
            
            # 項目
            cell = row.cells[0]
            cell.text = ""
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(str(i))
            run.font.size = Pt(11)
            run.font.name = '標楷體'
            run._element.rPr.rFonts.set(qn('w:eastAsia'), '標楷體')
            
            # 品名及規格
            cell = row.cells[1]
            cell.text = ""
            p = cell.paragraphs[0]
            run = p.add_run(item.get('name_spec', ''))
            run.font.size = Pt(11)
            run.font.name = '標楷體'
            run._element.rPr.rFonts.set(qn('w:eastAsia'), '標楷體')
            
            # 數量
            cell = row.cells[2]
            cell.text = ""
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(str(item.get('quantity', '')))
            run.font.size = Pt(11)
            run.font.name = '標楷體'
            run._element.rPr.rFonts.set(qn('w:eastAsia'), '標楷體')
            
            # 單位
            cell = row.cells[3]
            cell.text = ""
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(item.get('unit', ''))
            run.font.size = Pt(11)
            run.font.name = '標楷體'
            run._element.rPr.rFonts.set(qn('w:eastAsia'), '標楷體')
        
        # 其他事項
        doc.add_paragraph()
        other = doc.add_paragraph()
        run = other.add_run("其他事項：")
        run.bold = True
        run.font.size = Pt(12)
        run.font.name = '標楷體'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '標楷體')
        
        other_items = [
            "1.以上規格含同等品以上。",
            "2.廠商投標時必須檢附：",
            "　（1）規格說明或型錄（影本可）供本校審核。",
            "　（2）出廠（產地）證明。",
            "　（3）非大陸廠牌之產品切結書。",
            f"3.交貨期：自決標日起 {form_data.get('delivery_days', '30')} {form_data.get('delivery_type', '日曆天')}。",
            f"4.自標的物正式驗收完成後之次日起，得標廠商需提供 {form_data.get('warranty_years', '1')} 年以上免費保固服務，並提供原廠保固證明書。",
        ]
        
        # 加入廠商應提供文件
        required_docs = form_data.get('required_documents', [])
        doc_other_text = form_data.get('doc_other_text', '')
        
        if required_docs or doc_other_text:
            # 建立文件清單字串
            doc_list = []
            for i, doc_name in enumerate(required_docs, 1):
                doc_list.append(f"（{i}）{doc_name}")
            
            # 加入其他自訂文件
            if doc_other_text:
                other_lines = [line.strip() for line in doc_other_text.strip().split('\n') if line.strip()]
                for j, line in enumerate(other_lines, len(doc_list) + 1):
                    # 移除開頭的符號
                    clean_line = line.lstrip('•·-* ')
                    doc_list.append(f"（{j}）{clean_line}")
            
            if doc_list:
                other_items.append("5.廠商交貨時應提供下列文件：")
                for doc_item in doc_list:
                    other_items.append(f"　{doc_item}")
        
        for item in other_items:
            p = doc.add_paragraph()
            run = p.add_run(item)
            run.font.size = Pt(11)
            run.font.name = '標楷體'
            run._element.rPr.rFonts.set(qn('w:eastAsia'), '標楷體')
        
        # 簽章欄
        doc.add_paragraph()
        
        # 取得請購單位資訊
        requesting_unit = form_data.get('requesting_unit', form_data.get('department', ''))
        requester_name = form_data.get('requester_name', form_data.get('applicant_name', ''))
        unit_supervisor = form_data.get('unit_supervisor', form_data.get('supervisor_name', ''))
        unit_phone = form_data.get('unit_phone', form_data.get('contact_phone', ''))
        
        # 請購單位
        dept = doc.add_paragraph()
        run = dept.add_run(f"請購單位：{requesting_unit if requesting_unit else '　　　　　　'}")
        run.font.size = Pt(12)
        run.font.name = '標楷體'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '標楷體')
        
        # 請購人簽章（姓名淡灰色）
        sign1 = doc.add_paragraph()
        run = sign1.add_run("請購人或計畫主持人簽章：")
        run.font.size = Pt(12)
        run.font.name = '標楷體'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '標楷體')
        if requester_name:
            run_name = sign1.add_run(requester_name)
            run_name.font.size = Pt(12)
            run_name.font.name = '標楷體'
            run_name._element.rPr.rFonts.set(qn('w:eastAsia'), '標楷體')
            run_name.font.color.rgb = RGBColor(180, 180, 180)  # 淡灰色
        else:
            run_blank = sign1.add_run('　　　　　　')
            run_blank.font.size = Pt(12)
        run_phone = sign1.add_run(f"　　聯絡分機：{unit_phone if unit_phone else '　　　　'}")
        run_phone.font.size = Pt(12)
        run_phone.font.name = '標楷體'
        run_phone._element.rPr.rFonts.set(qn('w:eastAsia'), '標楷體')
        
        # 單位主管簽章（姓名淡灰色）
        sign2 = doc.add_paragraph()
        run = sign2.add_run("單位主管簽章：")
        run.font.size = Pt(12)
        run.font.name = '標楷體'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '標楷體')
        if unit_supervisor:
            run_name = sign2.add_run(unit_supervisor)
            run_name.font.size = Pt(12)
            run_name.font.name = '標楷體'
            run_name._element.rPr.rFonts.set(qn('w:eastAsia'), '標楷體')
            run_name.font.color.rgb = RGBColor(180, 180, 180)  # 淡灰色
        else:
            run_blank = sign2.add_run('　　　　　　')
            run_blank.font.size = Pt(12)
        
        # 提示文字
        hint = doc.add_paragraph()
        run = hint.add_run("※ 淡灰色姓名僅供參考，請親筆簽名或蓋章")
        run.font.size = Pt(8)
        run.font.name = '標楷體'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '標楷體')
        run.font.color.rgb = RGBColor(150, 150, 150)
        
        # 法規說明
        doc.add_paragraph()
        legal = doc.add_paragraph()
        run = legal.add_run("本案規格由請購人或計畫主持人設計規劃，規格內容係依政府採購法第26條製定。")
        run.bold = True
        run.font.size = Pt(10)
        run.font.name = '標楷體'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '標楷體')
        
        # 儲存到記憶體
        buffer = io.BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        return buffer.getvalue()
