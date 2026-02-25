"""
契約書產生器模組
================
根據採購類別和規格書內容自動產生採購契約書
"""

import os
import re
from datetime import datetime
from typing import Optional, Dict, Any


class ContractGenerator:
    """採購契約書產生器"""
    
    # 契約書範本 - 依採購類別區分
    CONTRACT_TEMPLATES = {
        "財物": {
            "title": "財物採購契約書",
            "articles": [
                ("契約標的", """
甲方向乙方採購下列財物：
一、品名：{case_name}
二、數量：詳如規格書
三、規格：詳如規格書（如附件）"""),
                
                ("契約金額", """
本契約總價為新臺幣 {budget_text} 元整（含稅）。
前項金額包含標的物價款、運費、安裝費、測試費、教育訓練費及其他為完成契約所需之一切費用。"""),
                
                ("付款方式", """
乙方完成履約並經甲方驗收合格後，檢具統一發票及相關文件向甲方請款，甲方應於收到請款文件後 30 日內付款。"""),
                
                ("履約期限", """
乙方應於決標日（或甲方通知日）次日起 {delivery_days} 日曆天內完成交貨、安裝及測試。
交貨地點：甲方指定地點。"""),
                
                ("驗收", """
一、乙方履約完成後，應以書面通知甲方進行驗收。
二、甲方應於收到通知後 30 日內完成驗收。
三、驗收標準：依規格書所載規格及數量驗收。
四、驗收不合格者，乙方應於 10 日內改善完成，届期未改善完成者，甲方得解除契約。"""),
                
                ("保固", """
一、保固期限：自全部完成履約並經驗收合格之次日起 {warranty_years} 年。
二、保固範圍：標的物在保固期限內，因乙方設計、施工或材料之瑕疵所致之損壞，由乙方負責免費修復。
三、乙方於接獲甲方通知後，應於 {repair_days} 小時內派員處理，不得藉故推諉。"""),
                
                ("逾期違約金", """
乙方逾期完成履約者，每逾期 1 日，應按契約總價千分之一計算違約金，由甲方自應付價款中扣除。
逾期違約金之總額以契約總價 20% 為上限。逾期超過 {max_delay_days} 日，甲方得解除契約。"""),
                
                ("契約變更", """
甲方於必要時得於契約所約定之範圍內，通知乙方變更契約。乙方於接獲通知後，除雙方另有協議外，應於 10 日內提出變更契約價金及其他條件之書面意見。"""),
                
                ("契約終止解除", """
有下列情形之一者，甲方得終止或解除契約：
一、乙方有破產或其他重大情事，致無法繼續履約者。
二、乙方拒絕履約或無正當理由而逾期履約者。
三、乙方履約有重大瑕疵，經甲方通知改善而未改善者。"""),
                
                ("智慧財產權", """
乙方保證其履約標的無侵害第三人之智慧財產權。如有第三人主張侵權，乙方應負責排除或處理，並負擔因此所生之一切費用及損害賠償。"""),
                
                ("保密條款", """
乙方因履約所知悉甲方之資料，除契約另有規定外，應予保密，不得洩漏予第三人或另作他用。"""),
                
                ("資安條款", """
乙方保證所交付之標的物不含大陸廠牌資通訊產品，且無資通安全疑慮。如有違反，乙方應負全部責任。"""),
            ]
        },
        
        "勞務": {
            "title": "勞務採購契約書",
            "articles": [
                ("契約標的", """
甲方委託乙方辦理下列勞務：
一、案名：{case_name}
二、服務內容：詳如規格書（如附件）
三、服務地點：甲方指定地點"""),
                
                ("契約金額", """
本契約總價為新臺幣 {budget_text} 元整（含稅）。
前項金額包含人事費、材料費、交通費、保險費及其他為完成契約所需之一切費用。"""),
                
                ("付款方式", """
{payment_terms}"""),
                
                ("履約期限", """
一、履約期間：自決標日（或甲方通知日）次日起 {delivery_days} 日曆天。
二、或自民國　年　月　日起至民國　年　月　日止。"""),
                
                ("履約管理", """
一、乙方應指派專人負責本契約之執行，並配合甲方之督導。
二、乙方應依契約規定之時間、地點及方式提供服務。
三、乙方人員執行本契約事務時，應遵守甲方之相關規定。"""),
                
                ("驗收", """
一、乙方完成履約後，應以書面通知甲方進行驗收。
二、甲方應於收到通知後 30 日內完成驗收。
三、乙方應提出履約成果報告書或相關佐證資料供甲方審核。"""),
                
                ("保固", """
自驗收合格之次日起 {warranty_years} 年，乙方對履約成果負保固責任。"""),
                
                ("逾期違約金", """
乙方逾期完成履約者，每逾期 1 日，應按契約總價千分之一計算違約金，由甲方自應付價款中扣除。"""),
                
                ("人員管理", """
一、乙方應確保執行本契約之人員具備相關專業能力。
二、乙方之履約人員有不適任情形，甲方得要求乙方更換之。
三、乙方應為其履約人員投保勞工保險及全民健康保險。"""),
                
                ("保密條款", """
一、乙方因履約所知悉甲方之資料，應予保密，不得洩漏予第三人。
二、乙方及其履約人員應簽署保密切結書。"""),
                
                ("資安條款", """
乙方履約過程中如涉及資通訊系統或服務，應確保無資安疑慮，不得使用大陸廠牌產品或服務。"""),
            ]
        },
        
        "工程": {
            "title": "工程採購契約書",
            "articles": [
                ("契約標的", """
甲方委託乙方施作下列工程：
一、工程名稱：{case_name}
二、工程地點：{location}
三、工程內容：詳如規格書及設計圖說（如附件）"""),
                
                ("契約金額", """
本契約總價為新臺幣 {budget_text} 元整（含稅）。
前項金額包含工料、機具設備、勞工安全衛生費、環境保護費、品質管制費、保險費及其他為完成契約所需之一切費用。"""),
                
                ("付款方式", """
{payment_terms}"""),
                
                ("履約期限", """
一、開工日期：決標日（或甲方通知日）次日起 10 日內開工。
二、完工日期：開工日起 {delivery_days} 日曆天內竣工。
三、如因天災或其他不可抗力因素致無法施工，得申請展延工期。"""),
                
                ("施工管理", """
一、乙方應指派專任工程人員常駐工地，負責施工管理。
二、乙方應於開工前提送施工計畫書，經甲方核可後始得施工。
三、乙方應依核定之施工計畫及相關法規施工。"""),
                
                ("材料及設備", """
一、施工所需材料設備，除契約另有規定外，由乙方供應。
二、主要材料進場前應送甲方審核，經核可後始得使用。
三、材料應符合契約規定之規格及品質，不得使用大陸製品。"""),
                
                ("品質管制", """
一、乙方應依契約規定辦理品質管制作業。
二、乙方應設置品管人員，負責施工品質之管制。
三、甲方得隨時派員查驗施工品質，乙方不得拒絕。"""),
                
                ("職業安全衛生", """
一、乙方應依「營造安全衛生設施標準」及相關法規辦理安全衛生事項。
二、乙方應負責施工期間之工地安全，如有傷亡事故，概由乙方負責。
三、乙方應為其施工人員投保勞工保險及意外險。"""),
                
                ("驗收", """
一、工程完工後，乙方應以書面通知甲方進行驗收。
二、甲方應於收到通知後 30 日內會同乙方進行驗收。
三、驗收不合格者，乙方應於限期內改善完成，届期未改善完成者，甲方得解除契約。"""),
                
                ("保固", """
一、保固期限：自全部工程完工並經驗收合格之次日起 {warranty_years} 年。
二、防水工程保固期限：驗收合格之次日起 3 年。
三、保固期間因施工不良所致損壞，乙方應於接獲通知後 {repair_days} 小時內免費修復。"""),
                
                ("逾期違約金", """
乙方逾期完工者，每逾期 1 日，應按契約總價千分之一計算違約金。
逾期違約金之總額以契約總價 20% 為上限。"""),
            ]
        },
        
        "資訊": {
            "title": "資訊服務採購契約書",
            "articles": [
                ("契約標的", """
甲方委託乙方辦理下列資訊服務：
一、案名：{case_name}
二、服務內容：詳如規格書（如附件）
三、系統功能需求：詳如規格書"""),
                
                ("契約金額", """
本契約總價為新臺幣 {budget_text} 元整（含稅）。
前項金額包含軟體開發費、硬體設備費、安裝測試費、教育訓練費、技術移轉費及其他為完成契約所需之一切費用。"""),
                
                ("付款方式", """
{payment_terms}"""),
                
                ("履約期限", """
一、履約期間：自決標日（或甲方通知日）次日起 {delivery_days} 日曆天內完成。
二、各階段期程：
　　（一）需求訪談及系統分析：簽約後 {phase1_days} 日內。
　　（二）系統設計及開發：系統分析核定後 {phase2_days} 日內。
　　（三）系統測試及上線：開發完成後 {phase3_days} 日內。"""),
                
                ("系統開發", """
一、乙方應依甲方需求進行系統分析設計，並提送相關文件供甲方審核。
二、各階段文件經甲方核定後，始得進行下一階段工作。
三、乙方應採用安全之程式開發方法，確保系統無資安漏洞。"""),
                
                ("測試驗收", """
一、乙方應提出測試計畫書，經甲方核可後進行系統測試。
二、測試完成後，乙方應提出測試報告，供甲方審核驗收。
三、驗收不合格者，乙方應於 10 日內修正完成。"""),
                
                ("教育訓練", """
一、乙方應提供系統操作教育訓練至少 {training_hours} 小時。
二、訓練對象、時間及地點由甲方指定。
三、乙方應提供完整之操作手冊及教育訓練教材。"""),
                
                ("技術移轉", """
一、乙方應將系統相關技術文件完整移轉予甲方。
二、移轉文件包含但不限於：系統架構文件、程式原始碼、資料庫設計文件、操作手冊、維護手冊。
三、程式原始碼應提供完整註解及說明。"""),
                
                ("智慧財產權", """
一、乙方為履行本契約所完成之著作，其著作財產權歸甲方所有。
二、乙方不得將本契約之成果使用於其他專案或轉讓第三人。"""),
                
                ("保固維護", """
一、保固期限：自驗收合格之次日起 {warranty_years} 年。
二、保固期間乙方應提供免費系統維護及問題修復服務。
三、乙方應於接獲通知後 {repair_days} 小時內回應，並於 {fix_days} 小時內修復完成。"""),
                
                ("資通安全", """
一、乙方應遵守資通安全管理法及相關法規。
二、系統不得使用大陸廠牌軟硬體，且應通過資安檢測。
三、乙方及其人員應簽署保密切結書，確保甲方資料安全。"""),
            ]
        },
    }
    
    @classmethod
    def generate(cls, 
                 category: str,
                 case_info: Dict[str, Any],
                 spec_content: str,
                 funding_source: str = "校內款") -> str:
        """
        產生契約書內容
        
        Args:
            category: 採購類別 (財物/勞務/工程/資訊)
            case_info: 採購案資訊 (case_name, budget, delivery_days, warranty_years 等)
            spec_content: 規格書內容
            funding_source: 經費來源
        
        Returns:
            契約書文字內容
        """
        # 取得範本
        template = cls.CONTRACT_TEMPLATES.get(category, cls.CONTRACT_TEMPLATES["財物"])
        
        # 準備替換變數
        budget = case_info.get("budget", 0)
        budget_text = f"{budget:,}" if budget else "＿＿＿＿＿＿"
        
        variables = {
            "case_name": case_info.get("case_name", "○○採購案"),
            "budget_text": budget_text,
            "delivery_days": case_info.get("delivery_days", "30"),
            "warranty_years": case_info.get("warranty_years", "1"),
            "repair_days": "24",  # 維修回應時間
            "fix_days": "72",     # 修復時間
            "max_delay_days": "30",  # 最大逾期天數
            "location": "○○市○○區○○路○號",
            "training_hours": "8",
            "phase1_days": "30",
            "phase2_days": "60", 
            "phase3_days": "30",
            "payment_terms": cls._get_payment_terms(category, budget),
        }
        
        # 產生契約內容
        today = datetime.now()
        contract_lines = []
        
        # 標題
        contract_lines.append(f"{'=' * 50}")
        contract_lines.append(f"{template['title']}")
        contract_lines.append(f"{'=' * 50}")
        contract_lines.append("")
        
        # 前言
        contract_lines.append("立契約書人：")
        contract_lines.append("甲方：康寧學校財團法人康寧大學")
        contract_lines.append("代表人：○○○ 校長")
        contract_lines.append("地址：臺北市內湖區康寧路三段75巷137號")
        contract_lines.append("")
        contract_lines.append("乙方：○○○股份有限公司")
        contract_lines.append("代表人：○○○")
        contract_lines.append("統一編號：")
        contract_lines.append("地址：")
        contract_lines.append("")
        contract_lines.append(f"茲因甲方辦理「{variables['case_name']}」採購案，經公開招標/比價/議價程序，由乙方得標，雙方同意訂立本契約，共同遵守，條款如下：")
        contract_lines.append("")
        
        # 各條款
        for i, (article_name, article_content) in enumerate(template["articles"], 1):
            contract_lines.append(f"第 {cls._to_chinese_number(i)} 條　{article_name}")
            
            # 替換變數
            content = article_content.format(**variables)
            contract_lines.append(content.strip())
            contract_lines.append("")
        
        # 附則
        article_count = len(template["articles"])
        
        # 爭議處理
        contract_lines.append(f"第 {cls._to_chinese_number(article_count + 1)} 條　爭議處理")
        contract_lines.append("""
一、本契約之解釋及履行，以中華民國法律為準據法。
二、因本契約發生之爭議，甲乙雙方同意以臺灣臺北地方法院為第一審管轄法院。""")
        contract_lines.append("")
        
        # 契約份數
        contract_lines.append(f"第 {cls._to_chinese_number(article_count + 2)} 條　契約份數")
        contract_lines.append("""
本契約書正本貳份，由甲乙雙方各執乙份為憑。""")
        contract_lines.append("")
        
        # 附件
        contract_lines.append(f"第 {cls._to_chinese_number(article_count + 3)} 條　契約附件")
        contract_lines.append("""
下列文件為本契約之一部分，與本契約具有同等效力：
一、規格書
二、投標須知
三、乙方投標文件
四、其他經甲方認定之文件""")
        contract_lines.append("")
        
        # 簽章欄
        contract_lines.append("")
        contract_lines.append("立契約書人")
        contract_lines.append("")
        contract_lines.append("甲方：康寧學校財團法人康寧大學")
        contract_lines.append("代表人：　　　　　　　　　　　（簽章）")
        contract_lines.append("地址：臺北市內湖區康寧路三段75巷137號")
        contract_lines.append("")
        contract_lines.append("乙方：")
        contract_lines.append("代表人：　　　　　　　　　　　（簽章）")
        contract_lines.append("統一編號：")
        contract_lines.append("地址：")
        contract_lines.append("")
        contract_lines.append(f"中　華　民　國　{today.year - 1911}　年　{today.month}　月　{today.day}　日")
        
        return "\n".join(contract_lines)
    
    @staticmethod
    def _get_payment_terms(category: str, budget: int) -> str:
        """取得付款條件"""
        if category == "工程" and budget >= 1000000:
            return """
依工程進度分期付款：
一、完成進度達 30% 時，支付契約總價之 30%。
二、完成進度達 60% 時，支付契約總價之 30%。
三、驗收合格後，支付契約總價之 40%。"""
        elif category == "資訊" and budget >= 500000:
            return """
依履約階段分期付款：
一、需求分析及系統設計完成並經核定後，支付契約總價之 30%。
二、系統開發完成並通過測試後，支付契約總價之 40%。
三、驗收合格後，支付契約總價之 30%。"""
        elif category == "勞務":
            return """
乙方完成履約並經甲方驗收合格後，檢具統一發票及相關文件向甲方請款，甲方應於收到請款文件後 30 日內付款。"""
        else:
            return """
乙方完成履約並經甲方驗收合格後，檢具統一發票及相關文件向甲方請款，甲方應於收到請款文件後 30 日內付款。"""
    
    @staticmethod
    def _to_chinese_number(num: int) -> str:
        """數字轉中文"""
        chinese = ["零", "一", "二", "三", "四", "五", "六", "七", "八", "九", 
                   "十", "十一", "十二", "十三", "十四", "十五", "十六", "十七", "十八", "十九", "二十"]
        if num <= 20:
            return chinese[num]
        elif num < 30:
            return f"二十{chinese[num - 20]}" if num > 20 else "二十"
        else:
            return str(num)


def generate_contract_docx(contract_text: str, output_path: str) -> bool:
    """
    將契約書內容產生為 Word 文件
    
    Args:
        contract_text: 契約書文字內容
        output_path: 輸出檔案路徑
    
    Returns:
        是否成功
    """
    try:
        import subprocess
        
        # 建立 JavaScript 檔案
        js_content = _create_docx_js(contract_text)
        js_path = output_path.replace('.docx', '.js')
        
        with open(js_path, 'w', encoding='utf-8') as f:
            f.write(js_content)
        
        # 執行 Node.js 產生 docx
        result = subprocess.run(
            ['node', js_path],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        # 清理 js 檔
        if os.path.exists(js_path):
            os.remove(js_path)
        
        return result.returncode == 0 and os.path.exists(output_path)
        
    except Exception as e:
        print(f"產生 Word 文件失敗: {e}")
        return False


def _create_docx_js(contract_text: str) -> str:
    """建立產生 docx 的 JavaScript 程式碼"""
    # 將契約文字轉換為 JavaScript 陣列
    lines = contract_text.split('\n')
    
    paragraphs_js = []
    for line in lines:
        line = line.replace('\\', '\\\\').replace('"', '\\"').replace("'", "\\'")
        
        if line.startswith('='):
            # 分隔線
            continue
        elif line.strip() == "":
            # 空行
            paragraphs_js.append('new Paragraph({ children: [] })')
        elif '契約書' in line and len(line) < 20:
            # 標題
            paragraphs_js.append(f'''new Paragraph({{
                alignment: AlignmentType.CENTER,
                spacing: {{ before: 400, after: 400 }},
                children: [new TextRun({{ text: "{line}", bold: true, size: 36 }})]
            }})''')
        elif line.startswith('第') and '條' in line:
            # 條款標題
            paragraphs_js.append(f'''new Paragraph({{
                spacing: {{ before: 300, after: 100 }},
                children: [new TextRun({{ text: "{line}", bold: true, size: 24 }})]
            }})''')
        elif line.startswith('立契約書人') or line.startswith('甲方：') or line.startswith('乙方：'):
            # 簽章區
            paragraphs_js.append(f'''new Paragraph({{
                spacing: {{ before: 100, after: 100 }},
                children: [new TextRun({{ text: "{line}", size: 24 }})]
            }})''')
        elif line.startswith('中　華　民　國'):
            # 日期
            paragraphs_js.append(f'''new Paragraph({{
                alignment: AlignmentType.CENTER,
                spacing: {{ before: 400 }},
                children: [new TextRun({{ text: "{line}", size: 24 }})]
            }})''')
        else:
            # 一般內容
            paragraphs_js.append(f'''new Paragraph({{
                spacing: {{ after: 50 }},
                children: [new TextRun({{ text: "{line}", size: 24 }})]
            }})''')
    
    js_code = f'''const {{ Document, Packer, Paragraph, TextRun, AlignmentType }} = require('docx');
const fs = require('fs');

const doc = new Document({{
    styles: {{
        default: {{
            document: {{
                run: {{ font: "標楷體", size: 24 }}
            }}
        }}
    }},
    sections: [{{
        properties: {{
            page: {{
                margin: {{ top: 1440, right: 1440, bottom: 1440, left: 1440 }}
            }}
        }},
        children: [
            {','.join(paragraphs_js)}
        ]
    }}]
}});

Packer.toBuffer(doc).then(buffer => {{
    fs.writeFileSync("{output_path}", buffer);
    console.log("契約書已產生");
}});
'''
    return js_code
