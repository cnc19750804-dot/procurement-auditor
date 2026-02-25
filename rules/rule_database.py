"""
規則資料庫
==========
管理品牌清單、檢核規則、規格書範本等靜態資料
支援從 YAML 檔案載入規則 (可選)
"""

import os
import re
from typing import Dict, List, Optional
from functools import lru_cache

# 嘗試載入 YAML 支援
try:
    import yaml
    YAML_AVAILABLE = True
except ImportError:
    YAML_AVAILABLE = False


class JointSupplyContractInfo:
    """共同供應契約資訊資料庫"""
    
    CONTRACTS = {
        "LP5-114035": {
            "name": "二手影印機租賃",
            "category": "事務設備",
            "period": "114年12月05日起至115年11月30日止",
            "notes": [
                "第2組『雷射彩色數位式影印基本張數型』、第3組『噴墨彩色數位式影印基本張數型』訂購時須一併下訂租賃期間預估影印數量。",
                "第2組訂購時須填入第7-8項（預估影印數量），第3組須填入第9-10項。",
                "依據契約第六、(三)條規定，於最後1次驗收付款時，須於驗收紀錄內記載全案付款金額及列印張數。",
                "每筆訂單「單一規格項目」訂購數量不得超過該契約品項之可訂購數量。",
                "如交貨機型具傳真功能，應一併檢附NCC「電信終端設備審定證明」或「型式認證證明」影本。",
            ],
        },
        "LP5-114036": {
            "name": "傳真機及影印機",
            "category": "事務設備",
            "period": "114年12月04日起至115年11月30日止",
            "notes": [
                "每筆訂單「單一規格項目」訂購數量不得超過該契約品項之可訂購數量。",
                "下訂前請先洽立約商確認產品是否取得環保標章或節能標章。",
            ],
        },
        "LP5-114025": {
            "name": "投影機設備",
            "category": "事務設備",
            "period": "114年11月01日起至115年10月31日止",
            "notes": [
                "每筆訂單「單一規格項目」訂購數量不得超過該契約品項之可訂購數量（依契約條款第五、(二)條）。",
                "下訂前請先洽立約商確認產品是否取得環保標章或節能標章。",
            ],
        },
        "LP5-114031": {
            "name": "印刷機油墨版紙",
            "category": "事務設備",
            "period": "114年11月01日起至115年10月31日止",
            "notes": [
                "⚠️ 每次訂購金額至少達新臺幣5,000元為原則。",
                "訂購金額低於5,000元者，立約商得不接受訂購或其運送費用由訂購機關核實支付。",
                "如與立約商另有議定交貨期限者，從其約定，並以雙方商定之交貨期限計算逾期罰款。",
                "每筆訂單「單一規格項目」訂購數量不得超過該契約品項之可訂購數量。",
            ],
        },
        "LP5-114004": {
            "name": "印刷機原廠油墨版紙及零配件",
            "category": "事務設備",
            "period": "114年07月01日起至115年06月30日止",
            "procurement_method": "限制性招標（採購法第22條第1項第4款）",
            "notes": [
                "⚠️ 本案係依據政府採購法第22條第1項第4款以限制性招標方式辦理。",
                "⚠️ 採購前請先依政府採購法施行細則第23條之1第1項規定，簽報機關首長或其授權人員核准採限制性招標方式辦理採購。",
                "⚠️ 每次訂購金額至少達新臺幣5,000元為原則（隨機器訂購者不在此限）。",
                "訂購金額低於5,000元者，其運送費用由訂購機關核實支付。",
                "每筆訂單「單一規格項目」訂購數量不得超過該契約品項之可訂購數量。",
                "如發現共契品項價格高於市場行情，請利用政府電子採購網之市價通報機制通報處理。",
            ],
        },
        "LP5-114008": {
            "name": "傳真機及影印機耗材",
            "category": "事務設備",
            "period": "114年07月01日起至115年06月30日止",
            "procurement_method": "限制性招標（採購法第22條第1項第4款）",
            "notes": [
                "⚠️ 本案係依據政府採購法第22條第1項第4款以限制性招標方式辦理。",
                "⚠️ 採購前請先依政府採購法施行細則第23條之1規定，簽報機關首長或其授權人員核准採限制性招標方式辦理採購。",
                "⚠️ 每次訂購金額至少達新臺幣5,000元為原則（隨機器訂購者不在此限）。",
                "訂購金額低於5,000元者，其運送費用由訂購機關核實支付。單一訂單未達最低訂購金額者，立約商得不接受訂購。",
                "每筆訂單「單一規格項目」訂購數量不得超過該契約品項之可訂購數量。",
                "★ 第9組RICOH第68項替代後為【RICOH D0DZ2240】；第70項替代後為【RICOH D0E12240】。",
            ],
        },
        "LP5-113051": {
            "name": "印刷設備",
            "category": "事務設備",
            "period": "114年03月01日起至115年2月28日止",
            "notes": [
                "每筆訂單「單一規格項目」訂購數量不得超過該契約品項之可訂購數量（依契約條款第六、(四)條）。",
            ],
        },
        "LP5-114024": {
            "name": "回收再利用碳粉匣",
            "category": "事務設備",
            "period": "114年08月08日起至115年08月07日止",
            "notes": [
                "本品項為【環保標章產品】，符合機關綠色採購規定。",
                "單筆訂購限1~60支。",
                "請確認現有設備機型後再選擇適用耗材。",
                "部分項次已廢標，訂購前請至政府電子採購網確認有效品項。",
            ],
        },
        "LP5-113046": {
            "name": "個人電腦",
            "category": "資訊設備",
            "period": "113年11月01日起至114年10月31日止",
            "notes": [
                "第1組為個人電腦之主機，第2組為顯示器，第3組為筆記型電腦。",
                "投標廠商須檢附環境部廢資訊物品回收清除處理費繳款證明。",
                "作業系統須提供原廠合法系統還原功能，內含完整作業系統及驅動程式。",
            ],
        },
    }
    
    @classmethod
    def get_contract_info(cls, contract_id: str) -> Optional[Dict]:
        """取得共契資訊"""
        return cls.CONTRACTS.get(contract_id)
    
    @classmethod
    def get_notes_text(cls, contract_id: str) -> str:
        """取得共契注意事項文字（用於規格書）"""
        info = cls.CONTRACTS.get(contract_id)
        if not info:
            return ""
        
        lines = [f"【共同供應契約注意事項】（{info['name']}）"]
        lines.append(f"契約期間：{info['period']}")
        
        if info.get('procurement_method'):
            lines.append(f"採購方式：{info['procurement_method']}")
        
        for note in info.get('notes', []):
            lines.append(f"• {note}")
        
        return "\n".join(lines)
    
    @classmethod
    def get_all_contracts(cls) -> Dict:
        """取得所有共契資訊"""
        return cls.CONTRACTS.copy()


class BrandDatabase:
    """品牌資料庫"""
    
    # 一般品牌清單 (指定品牌需加註同等品)
    GENERAL_BRANDS = frozenset([
        # 電腦與 3C
        "Sony", "ASUS", "Acer", "Dell", "HP", "Lenovo", "Apple", "iPad", 
        "MacBook", "iPhone", "Samsung", "LG", "Panasonic", "Canon", "Nikon",
        "Epson", "Brother", "BenQ", "ViewSonic", "MSI", "GIGABYTE", "ASRock",
        # 軟體
        "Windows", "Office", "Adobe", "Oracle", "SAP", "Salesforce", "VMware",
        "Microsoft", "Google", "AWS", "Azure",
        # 網通與資安
        "Fortinet", "Cisco", "Juniper", "Palo Alto", "F5", "Aruba", "Ubiquiti",
        # 醫療與專業設備
        "Laerdal", "挪度", "SimMan", "Paramount", "Topcon", "Nidek", 
        "Zeiss", "Olympus", "Leica", "Hamamatsu", "Philips", "GE",
        # 教育
        "LEGO", "樂高",
        # 其他常見品牌
        "Toyota", "Honda", "Ford", "Tesla", "Intel", "AMD", "NVIDIA",
    ])
    
    # 資安禁用廠商 (資通安全管理法)
    BANNED_VENDORS = {
        # 監控設備
        "Hikvision": "海康威視 (資安疑慮 - 監控設備)",
        "海康": "海康威視 (資安疑慮 - 監控設備)",
        "海康威視": "海康威視 (資安疑慮 - 監控設備)",
        "Dahua": "大華科技 (資安疑慮 - 監控設備)",
        "大華": "大華科技 (資安疑慮 - 監控設備)",
        # 無人機
        "DJI": "大疆創新 (資安疑慮 - 無人機)",
        "大疆": "大疆創新 (資安疑慮 - 無人機)",
        # === 監視/安防設備 ===
        "Hikvision": "海康威視 (資安疑慮 - 監視設備)",
        "海康威視": "海康威視 (資安疑慮 - 監視設備)",
        "海康": "海康威視 (資安疑慮 - 監視設備)",
        "Dahua": "浙江大華 (資安疑慮 - 監視設備)",
        "大華": "浙江大華 (資安疑慮 - 監視設備)",
        "Uniview": "宇視科技 (資安疑慮 - 監視設備)",
        "宇視": "宇視科技 (資安疑慮 - 監視設備)",
        "Foscam": "福斯康姆 (資安疑慮 - 網路攝影機)",
        
        # === 網通設備 ===
        "TP-Link": "普聯技術 (資安疑慮 - 網通設備)",
        "TP Link": "普聯技術 (資安疑慮 - 網通設備)",
        "普聯": "普聯技術 (資安疑慮 - 網通設備)",
        "Tenda": "騰達 (資安疑慮 - 網通設備)",
        "騰達": "騰達 (資安疑慮 - 網通設備)",
        "TOTOLINK": "TOTOLINK (資安疑慮 - 網通設備)",
        
        # === 通訊設備 ===
        "Huawei": "華為 (資安疑慮 - 通訊設備)",
        "華為": "華為 (資安疑慮 - 通訊設備)",
        "HUAWEI": "華為 (資安疑慮 - 通訊設備)",
        "ZTE": "中興通訊 (資安疑慮 - 通訊設備)",
        "中興": "中興通訊 (資安疑慮 - 通訊設備)",
        "Hytera": "海能達 (資安疑慮 - 無線電設備)",
        "海能達": "海能達 (資安疑慮 - 無線電設備)",
        
        # === 手機/行動裝置 ===
        "Xiaomi": "小米 (資安疑慮 - 大陸品牌)",
        "小米": "小米 (資安疑慮 - 大陸品牌)",
        "MI ": "小米 (資安疑慮 - 大陸品牌)",
        "OPPO": "OPPO/歐加 (資安疑慮 - 大陸品牌)",
        "歐加": "OPPO/歐加 (資安疑慮 - 大陸品牌)",
        "Vivo": "Vivo (資安疑慮 - 大陸品牌)",
        "vivo": "Vivo (資安疑慮 - 大陸品牌)",
        "Realme": "Realme/真我 (資安疑慮 - 大陸品牌)",
        "真我": "Realme/真我 (資安疑慮 - 大陸品牌)",
        "OnePlus": "一加 (資安疑慮 - 大陸品牌)",
        "一加": "一加 (資安疑慮 - 大陸品牌)",
        "Honor": "榮耀 (資安疑慮 - 大陸品牌)",
        "榮耀": "榮耀 (資安疑慮 - 大陸品牌)",
        "Meizu": "魅族 (資安疑慮 - 大陸品牌)",
        "魅族": "魅族 (資安疑慮 - 大陸品牌)",
        "Nubia": "努比亞 (資安疑慮 - 大陸品牌)",
        "努比亞": "努比亞 (資安疑慮 - 大陸品牌)",
        "SUGAR": "SUGAR 糖果手機 (資安疑慮 - 大陸品牌)",
        
        # === 電腦/電視/家電 ===
        "Lenovo": "聯想 (資安疑慮 - 大陸品牌)",
        "聯想": "聯想 (資安疑慮 - 大陸品牌)",
        "Hisense": "海信 (資安疑慮 - 大陸品牌)",
        "海信": "海信 (資安疑慮 - 大陸品牌)",
        "Great Wall": "長城電腦 (資安疑慮 - 大陸品牌)",
        "長城電腦": "長城電腦 (資安疑慮 - 大陸品牌)",
        "長城計算機": "長城電腦 (資安疑慮 - 大陸品牌)",
        
        # === 無人機 ===
        "DJI": "大疆 (資安疑慮 - 無人機)",
        "大疆": "大疆 (資安疑慮 - 無人機)",
        "ZeroTech": "零度智控 (資安疑慮 - 無人機)",
        "零度智控": "零度智控 (資安疑慮 - 無人機)",
    }
    
    @classmethod
    def is_banned(cls, text: str) -> List[tuple]:
        """檢查文字中是否包含禁用廠商
        
        Returns:
            List of (keyword, description) tuples
        """
        found = []
        text_lower = text.lower()
        
        # 排除清單：這些詞彙包含禁用關鍵字但不是禁用廠商
        exclusions = {
            'mi': ['hdmi', 'mini', 'admin', 'premium', 'semi', 'midi', 'bsmi'],
            'zte': ['gazette'],
            'honor': ['honorary', 'honored'],
            'vivo': ['vivosmart'],  # Garmin 產品
        }
        
        for keyword, desc in cls.BANNED_VENDORS.items():
            keyword_lower = keyword.lower().strip()
            
            # 檢查是否在文字中
            if keyword_lower in text_lower:
                # 檢查是否為排除項目
                is_excluded = False
                if keyword_lower in exclusions:
                    for exc in exclusions[keyword_lower]:
                        if exc in text_lower:
                            is_excluded = True
                            break
                
                # 對於短關鍵字（如 MI、ZTE），使用更嚴格的匹配
                if len(keyword_lower) <= 3 and keyword_lower.isalpha():
                    import re
                    # 需要是獨立詞彙（前後有空格、標點或行首/行尾）
                    pattern = r'(?<![a-zA-Z])' + re.escape(keyword_lower) + r'(?![a-zA-Z])'
                    if not re.search(pattern, text_lower):
                        is_excluded = True
                
                if not is_excluded:
                    found.append((keyword, desc))
        
        return found
    
    @classmethod
    def find_brands(cls, text: str) -> List[str]:
        """在文字中尋找品牌名稱"""
        found = []
        for brand in cls.GENERAL_BRANDS:
            # 英文品牌用 word boundary
            if brand.isascii():
                if re.search(r'(?i)\b' + re.escape(brand) + r'\b', text):
                    found.append(brand)
            # 中文品牌直接搜尋
            elif brand in text:
                found.append(brand)
        return found


class RulePatterns:
    """檢核規則模式"""
    
    # 規則原始資料 (可從 YAML 載入覆蓋)
    _RULES_RAW = [
        # === 品牌與規格限制 ===
        {
            "id": "R001",
            "name": "原廠授權限制",
            "pattern": r"原廠授權|原廠證明|原廠認證",
            "severity": "HIGH",
            "category": "資格限制",
            "suggestion": "建議改為「原廠或其授權代理商出具之證明文件」，避免限制競爭。",
            "legal_basis": "採購法第26條：不得限制競爭"
        },
        {
            "id": "R002",
            "name": "特定規格型號",
            "pattern": r"型號[：:]\s*\w+[-]?\w+|限用|僅限|必須使用",
            "severity": "MEDIUM",
            "category": "規格綁定",
            "suggestion": "避免指定特定型號，改以功能規格描述需求。",
            "legal_basis": "採購法第26條"
        },
        {
            "id": "R003",
            "name": "過高資本額要求",
            "pattern": r"資本額[新台幣臺幣\s]*(\d{1,3}[,，]?\d{3})[萬万]|實收資本",
            "severity": "MEDIUM",
            "category": "資格限制",
            "suggestion": "資本額門檻應與採購規模相當，避免不當排除中小企業。",
            "legal_basis": "採購法第37條：投標廠商資格"
        },
        
        # === 出國採購 ===
        {
            "id": "R010",
            "name": "未優先本國航空",
            "pattern": r"出國|機票|航班|飛機",
            "negative_pattern": r"本國籍|國籍航空|華航|長榮|星宇",
            "severity": "MEDIUM",
            "category": "出國規範",
            "suggestion": "應載明「優先搭乘本國籍航空公司班機」。",
            "legal_basis": "中央政府各機關派赴國外各地區出差人員生活費日支數額表"
        },
        {
            "id": "R011",
            "name": "缺少旅平險規範",
            "pattern": r"出國|海外|國外",
            "negative_pattern": r"旅平險|旅遊平安險|意外險|保險",
            "severity": "LOW",
            "category": "出國規範",
            "suggestion": "建議載明投保旅遊平安險之最低保額及附加險種。",
            "legal_basis": "機關委託旅行社代辦出國事項作業要點"
        },
        
        # === 工程採購 ===
        # 注意：pattern 需排除財物採購的安裝/拆除作業 (如舊機拆除、設備安裝)
        {
            "id": "R020",
            "name": "漏列安衛費",
            "pattern": r"工程案|修繕工程|施工期|營建|裝修工程|拆除工程|新建|改建|增建",
            "negative_pattern": r"安衛費|職業安全衛生|安全衛生費",
            "severity": "HIGH",
            "category": "工程規範",
            "suggestion": "工程案應編列安衛費用，依工程規模約佔總價 2.5%~3%。",
            "legal_basis": "職業安全衛生法第26條"
        },
        {
            "id": "R021",
            "name": "漏列環保清運",
            "pattern": r"工程案|修繕工程|施工期|拆除工程|營建廢棄物",
            "negative_pattern": r"廢棄物清理|清運|環保",
            "severity": "LOW",
            "category": "工程規範",
            "suggestion": "建議載明營建廢棄物清理責任與費用。",
            "legal_basis": "廢棄物清理法"
        },
        {
            "id": "R022",
            "name": "工程保險未載明",
            "pattern": r"工程|營建|施工",
            "negative_pattern": r"工程險|營造險|保險",
            "severity": "MEDIUM",
            "category": "工程規範",
            "suggestion": "工程案應載明承包商需投保營造綜合保險。",
            "legal_basis": "採購法第74條"
        },
        
        # === 勞務採購 ===
        {
            "id": "R030",
            "name": "派駐人力勞權",
            "pattern": r"派駐|駐點|駐廠|清潔|保全|警衛",
            "negative_pattern": r"勞健保|勞工保險|全民健康保險",
            "severity": "HIGH",
            "category": "勞務規範",
            "suggestion": "應載明廠商須依法為派駐人員投保勞健保。",
            "legal_basis": "勞動基準法、勞工保險條例"
        },
        {
            "id": "R031",
            "name": "基本工資檢核",
            "pattern": r"月薪|時薪|薪資",
            "severity": "INFO",
            "category": "勞務規範",
            "suggestion": "請確認契約金額是否足以支付基本工資 (114年：月薪28,590元、時薪190元)。",
            "legal_basis": "基本工資審議辦法"
        },
        {
            "id": "R032",
            "name": "勞務履約保證",
            "pattern": r"清潔|保全|警衛|駐點",
            "negative_pattern": r"履約保證|保證金",
            "severity": "LOW",
            "category": "勞務規範",
            "suggestion": "建議要求廠商繳納履約保證金，確保服務品質。",
            "legal_basis": "採購法第30條"
        },
        
        # === 資訊採購 ===
        # 注意：這些規則針對「資訊系統開發」案，不適用於單純硬體採購
        {
            "id": "R040",
            "name": "軟體授權不明",
            "pattern": r"軟體開發|系統開發|程式設計|客製化系統|系統建置",
            "negative_pattern": r"授權|License|版權|使用權",
            "severity": "MEDIUM",
            "category": "資訊規範",
            "suggestion": "應載明軟體授權方式 (買斷/訂閱)、數量及期限。",
            "legal_basis": "著作權法"
        },
        {
            "id": "R041",
            "name": "資料歸屬不明",
            "pattern": r"系統開發|客製化|程式設計|網站建置|平台開發|資料庫開發",
            "negative_pattern": r"資料歸屬|智慧財產|著作權歸屬|原始碼歸|著作權.*歸.*機關",
            "severity": "HIGH",
            "category": "資訊規範",
            "suggestion": "應載明系統原始碼及資料之智慧財產權歸屬。",
            "legal_basis": "採購契約要項第42條"
        },
        {
            "id": "R042",
            "name": "資安等級未載明",
            "pattern": r"系統開發|網站建置|平台開發|資訊系統|線上服務",
            "negative_pattern": r"資安|弱點掃描|滲透測試|ISMS|資通安全",
            "severity": "MEDIUM",
            "category": "資訊規範",
            "suggestion": "建議載明資安檢測要求 (弱點掃描、滲透測試等)。",
            "legal_basis": "資通安全管理法",
            "budget_threshold": 1000000
        },
        {
            "id": "R043",
            "name": "系統維護期未明",
            "pattern": r"系統開發|網站建置|平台開發|資訊系統",
            "negative_pattern": r"維護期|維運|SLA|服務水準",
            "severity": "MEDIUM",
            "category": "資訊規範",
            "suggestion": "應載明系統維護期限及服務水準協議 (SLA)。",
            "legal_basis": "採購契約要項"
        },
        
        # === 保固與驗收 ===
        {
            "id": "R050",
            "name": "保固期過短",
            "pattern": r"保固[：:\s]*(\d+)\s*[個月年]|保固期[：:\s]*(\d+)",
            "severity": "LOW",
            "category": "保固驗收",
            "suggestion": "一般設備建議至少1年保固，資訊設備建議3年以上。",
            "legal_basis": "採購契約要項"
        },
        {
            "id": "R051",
            "name": "缺少驗收標準",
            "pattern": r"驗收",
            "negative_pattern": r"驗收標準|驗收項目|驗收程序",
            "severity": "MEDIUM",
            "category": "保固驗收",
            "suggestion": "應明確載明驗收標準與程序，避免爭議。",
            "legal_basis": "採購法第71條"
        },
        {
            "id": "R052",
            "name": "逾期罰則未明",
            "pattern": r"交貨期限|履約期限|完工期限",
            "negative_pattern": r"逾期|罰款|違約金|罰則",
            "severity": "INFO",
            "category": "契約條款",
            "suggestion": "建議於契約中載明逾期違約金計算方式。",
            "legal_basis": "採購契約要項第17條",
            "budget_threshold": 1500000
        },
        
        # === 環保與節能 ===
        {
            "id": "R060",
            "name": "未載環保標章",
            "pattern": r"電腦|印表機|冷氣|空調|照明|燈具|影印機|碳粉",
            "negative_pattern": r"環保標章|節能標章|綠色採購",
            "severity": "LOW",
            "category": "環保規範",
            "suggestion": "機關優先採購環保標章產品，可列為評選加分項目。",
            "legal_basis": "機關優先採購環境保護產品辦法"
        },
        {
            "id": "R061",
            "name": "未考量能源效率",
            "pattern": r"冷氣|空調|冰箱|電熱水器",
            "negative_pattern": r"能源效率|EER|CSPF|一級能效",
            "severity": "LOW",
            "category": "環保規範",
            "suggestion": "建議載明能源效率等級要求，優先選用一級能效產品。",
            "legal_basis": "能源管理法"
        },
        
        # ============================================================
        # 以下規則依據「政府採購錯誤行為態樣 113年12月」新增
        # ============================================================
        
        # === 一、準備招標文件 ===
        {
            "id": "E001",
            "name": "限制異議權利",
            "pattern": r"不得異議|放棄異議|不得申訴|放棄申訴權",
            "severity": "CRITICAL",
            "category": "招標文件",
            "suggestion": "違反採購法第74、75條規定，廠商依法享有異議及申訴權利，不得於招標文件限制。",
            "legal_basis": "採購法第74條、第75條"
        },
        {
            "id": "E002",
            "name": "押標金沒收條款不當",
            "pattern": r"未繳交差額保證金.*押標金不予發還|押標金.*不予發還",
            "severity": "HIGH",
            "category": "招標文件",
            "suggestion": "曲解採購法第58條執行程序，押標金沒收條件應依法規規定。",
            "legal_basis": "採購法第58條"
        },
        {
            "id": "E003",
            "name": "不當無效標規定-標封騎縫章",
            "pattern": r"標封.*未蓋騎縫章.*無效|騎縫章.*不合格",
            "severity": "HIGH",
            "category": "招標文件",
            "suggestion": "不得以標封封口未蓋騎縫章為由判定無效標，此為法規所無之規定。",
            "legal_basis": "工程會96年5月8日工程企字第09600182560號令"
        },
        {
            "id": "E004",
            "name": "不當無效標規定-逐頁蓋章",
            "pattern": r"未逐頁蓋章.*無效|逐頁蓋章.*不合格|未逐頁用印",
            "severity": "HIGH",
            "category": "招標文件",
            "suggestion": "不得以投標文件未逐頁蓋章為由判定無效標，此為法規所無之規定。",
            "legal_basis": "工程會96年5月8日工程企字第09600182560號令"
        },
        {
            "id": "E005",
            "name": "不當無效標規定-字體格式",
            "pattern": r"字體大小.*不符.*無效|編排.*不符.*無效|裝訂方式.*無效",
            "severity": "MEDIUM",
            "category": "招標文件",
            "suggestion": "投標文件之編排、字體大小、裝訂方式與規定不符，不應作為無效標之理由。",
            "legal_basis": "工程會96年5月8日工程企字第09600182560號令"
        },
        {
            "id": "E006",
            "name": "履約期限過短疑慮",
            "pattern": r"[1-7]\s*日曆天|[1-7]\s*工作天|[1-7]\s*天內.*交貨|[1-7]\s*日內.*交貨",
            "severity": "MEDIUM",
            "category": "招標文件",
            "suggestion": "履約期限是否過短？請評估廠商備貨、運送所需合理時間，避免違反公平合理原則。",
            "legal_basis": "採購法第6條"
        },
        {
            "id": "E007",
            "name": "違約金過高疑慮",
            "pattern": r"罰.*總價.*[5-9]%|罰.*總價.*[1-9][0-9]%|每.*日.*[5-9]%|每.*日.*[1-9][0-9]%",
            "severity": "MEDIUM",
            "category": "招標文件",
            "suggestion": "逾期違約金是否過高？一般以每日千分之一至三為合理範圍，請檢視是否違反公平原則。",
            "legal_basis": "採購法第6條"
        },
        {
            "id": "E008",
            "name": "限使用機關標封",
            "pattern": r"限使用.*標封|須使用.*機關.*封套|未使用.*標封.*無效",
            "severity": "MEDIUM",
            "category": "招標文件",
            "suggestion": "不得限定廠商須使用機關提供之標封，否則為不當限制。",
            "legal_basis": "採購法第6條、第33條第1項"
        },
        
        # === 二、訂定廠商資格 ===
        {
            "id": "E010",
            "name": "限特定地區公會會員",
            "pattern": r"限.*公會會員|須為.*公會.*會員|具.*公會.*會員資格",
            "severity": "HIGH",
            "category": "廠商資格",
            "suggestion": "不得限定特定公會或特定地區公會之會員方可投標，應開放符合資格之各公會會員參與。",
            "legal_basis": "採購法第37條、資格標準第3條"
        },
        {
            "id": "E011",
            "name": "限國內或公部門實績",
            "pattern": r"限國內.*實績|須具.*國內.*經驗|僅.*國內.*實績|不採計.*國外",
            "severity": "HIGH",
            "category": "廠商資格",
            "suggestion": "不得限定國內或公部門實績，國外實績及私部門實績均應採認。",
            "legal_basis": "資格標準第14條"
        },
        {
            "id": "E012",
            "name": "限投標時設分公司",
            "pattern": r"投標時.*設有.*分公司|投標.*前.*設立.*維護站|須於.*設有.*服務據點",
            "severity": "HIGH",
            "category": "廠商資格",
            "suggestion": "不得限定投標時即須於指定地區設有分公司或維護站，可要求得標後設立。",
            "legal_basis": "資格標準第4條第1項第4款"
        },
        {
            "id": "E013",
            "name": "限投標時擁有設備",
            "pattern": r"投標時.*擁有.*設備|投標.*須具備.*機具|投標前.*備有",
            "severity": "HIGH",
            "category": "廠商資格",
            "suggestion": "不得限定投標時即須擁有指定設備，可於契約要求履約時具備。",
            "legal_basis": "資格標準第5條第1項第4款"
        },
        {
            "id": "E014",
            "name": "限投標時檢附原廠證明",
            "pattern": r"投標時.*原廠代理證明|投標.*檢附.*原廠.*供應證明|投標時.*原廠授權",
            "severity": "HIGH",
            "category": "廠商資格",
            "suggestion": "原廠代理證明、原廠供應證明等可要求履約時提出，不應限制投標時即須檢附。",
            "legal_basis": "採購法第37條、資格標準"
        },
        {
            "id": "E015",
            "name": "非特殊採購限ISO認證",
            "pattern": r"ISO\s*9001|CNS\s*12681|品質管理系統認證",
            "severity": "MEDIUM",
            "category": "廠商資格",
            "suggestion": "ISO 9001/CNS 12681認證屬特殊資格，非特殊或巨額採購不宜規定。請確認本案是否符合特殊採購要件。",
            "legal_basis": "採購法第36條第2項、資格標準第5條"
        },
        {
            "id": "E016",
            "name": "資格文件限正本",
            "pattern": r"資格.*正本|證明文件.*正本|開標.*攜帶.*正本",
            "severity": "MEDIUM",
            "category": "廠商資格",
            "suggestion": "資格文件不應一律要求正本，可允許影本並於必要時通知廠商提出正本查驗。",
            "legal_basis": "採購法第36條、資格標準第10條"
        },
        
        # === 三、訂定技術規格 ===
        {
            "id": "E020",
            "name": "公告金額以上未允許同等品",
            "pattern": r"限用|僅限|必須使用|不接受.*同等品|不允許.*替代",
            "severity": "HIGH",
            "category": "技術規格",
            "suggestion": "公告金額以上採購指定廠牌規格，應允許同等品參與競標。",
            "legal_basis": "採購法第26條第3項、施行細則第25條",
            "budget_threshold": 150000
        },
        {
            "id": "E021",
            "name": "型錄須蓋代理章",
            "pattern": r"型錄.*蓋.*代理.*章|型錄.*代理商.*用印",
            "severity": "MEDIUM",
            "category": "技術規格",
            "suggestion": "型錄之目的為佐證規格，不應要求須蓋代理廠商之章。",
            "legal_basis": "採購法第26條"
        },
        {
            "id": "E022",
            "name": "型錄須正本",
            "pattern": r"型錄.*正本|型錄.*不得影印|原廠型錄正本",
            "severity": "MEDIUM",
            "category": "技術規格",
            "suggestion": "型錄不應限制須為正本，影本或電子檔均應接受。",
            "legal_basis": "採購法第26條"
        },
        {
            "id": "E023",
            "name": "型錄規格須一字不差",
            "pattern": r"型錄.*一字不差|規格.*完全相符|型錄.*完全一致",
            "severity": "MEDIUM",
            "category": "技術規格",
            "suggestion": "不應要求型錄規格須與招標規格一字不差，應以實質符合為審查原則。",
            "legal_basis": "採購法第26條"
        },
        {
            "id": "E024",
            "name": "限相同廠牌組件",
            "pattern": r"同一廠牌|相同廠牌.*組成|須為同.*品牌",
            "severity": "MEDIUM",
            "category": "技術規格",
            "suggestion": "非屬必要不應限定不同組件須由相同廠牌組成，此舉可能限制競爭。",
            "legal_basis": "採購法第26條"
        },
        {
            "id": "E025",
            "name": "限進口品不允許國產",
            "pattern": r"限進口|須為進口|不接受國產|不允許.*國內.*製造",
            "severity": "HIGH",
            "category": "技術規格",
            "suggestion": "不得限定進口品而排除國產品，應以功能規格為準。",
            "legal_basis": "採購法第26條"
        },
        {
            "id": "E026",
            "name": "投標時須原廠製造證明",
            "pattern": r"投標.*原廠製造證明|投標時.*品質保證書",
            "severity": "MEDIUM",
            "category": "技術規格",
            "suggestion": "原廠製造證明、品質保證書可於履約時要求提出，不應限制投標時即須檢附。",
            "legal_basis": "採購法第26條"
        },
        
        # === 四、押標金保證金 ===
        {
            "id": "E030",
            "name": "押標金繳納方式限縮",
            "pattern": r"押標金.*限.*現金|押標金.*僅.*支票|不接受.*銀行.*保證",
            "severity": "HIGH",
            "category": "押標金保證金",
            "suggestion": "押標金繳納方式不得限縮，應依採購法第30條規定允許多元繳納方式。",
            "legal_basis": "採購法第30條第2項"
        },
        
        # === 五、等標期 ===
        {
            "id": "E040",
            "name": "等標期過短疑慮",
            "pattern": r"等標期[：:]*\s*[1-6]\s*[日天]|截止投標.*[1-6]\s*日",
            "severity": "HIGH",
            "category": "招標程序",
            "suggestion": "等標期是否符合招標期限標準？應考量案件複雜度及廠商準備投標文件所需時間。",
            "legal_basis": "採購法第28條、招標期限標準"
        },
        
        # === 十一、履約程序 ===
        {
            "id": "E050",
            "name": "大陸地區產品限制",
            "pattern": r"大陸.*產品|大陸.*貨品|中國.*製造|陸製",
            "negative_pattern": r"禁止.*大陸|不得.*大陸|不接受.*大陸",
            "severity": "INFO",
            "category": "履約管理",
            "suggestion": "如契約禁止大陸地區產品，應確實查驗，廠商繳交禁止之大陸產品屬錯誤行為態樣。",
            "legal_basis": "採購法第63條"
        },
        
        # === 其他常見問題 ===
        {
            "id": "E060",
            "name": "後續擴充未載明",
            "pattern": r"後續擴充|得擴充|擴充採購",
            "negative_pattern": r"擴充.*期間|擴充.*金額|擴充.*數量|擴充.*上限",
            "severity": "MEDIUM",
            "category": "招標文件",
            "suggestion": "招標文件載有後續擴充，應於公告載明擴充之期間、金額或數量。",
            "legal_basis": "採購法第22條第1項第7款"
        },
        {
            "id": "E061",
            "name": "單價決標未載預估數量",
            "pattern": r"單價決標|以單價.*決標",
            "negative_pattern": r"預估數量|預估.*數量|採購金額上限|數量上限",
            "severity": "HIGH",
            "category": "招標文件",
            "suggestion": "以單價決標者，應載明預估數量或採購金額上限。",
            "legal_basis": "施行細則第6條第5款、第64條之1"
        },
        {
            "id": "E062",
            "name": "轉包禁止條款",
            "pattern": r"轉包|分包",
            "negative_pattern": r"禁止轉包|不得轉包|轉包.*解除|轉包.*終止",
            "severity": "LOW",
            "category": "履約管理",
            "suggestion": "建議載明禁止轉包條款，轉包行為依法得解除契約、沒收履約保證金。",
            "legal_basis": "採購法第65條、第66條"
        },
        {
            "id": "E063",
            "name": "驗收付款期限",
            "pattern": r"驗收|付款",
            "negative_pattern": r"驗收.*日內|付款.*日內|撥付.*期限",
            "severity": "LOW",
            "category": "履約管理",
            "suggestion": "建議載明驗收及付款期限，依法應於一定期限內完成驗收及付款。",
            "legal_basis": "採購法第71條、第73條之1"
        },
        
        # ============================================================
        # 康寧大學校內採購規定 (依據 112 年採購驗收辦法)
        # ============================================================
        {
            "id": "K001",
            "name": "契約必備條款檢核",
            "pattern": r"契約|合約",
            "negative_pattern": r"品質.*保固|保固.*期限|交貨期限|履約保證|違約.*罰|罰則",
            "severity": "MEDIUM",
            "category": "校內規定",
            "suggestion": "依本校採購辦法第7條，契約應包含：品質要求、維護保證、保固期限、交貨期限、履約保證及延遲罰則。",
            "legal_basis": "康寧大學採購驗收辦法第7條 (112年版)"
        },
        {
            "id": "K002",
            "name": "獨家廠商須檢附證明",
            "pattern": r"獨家|專屬|唯一|獨賣",
            "negative_pattern": r"證明|切結|聲明書",
            "severity": "MEDIUM",
            "category": "校內規定",
            "suggestion": "依本校採購辦法第5條第4款，獨家廠商經營(含專屬權利、獨家製造或供應)須提供證明文件。",
            "legal_basis": "康寧大學採購驗收辦法第5條第4款 (112年版)"
        },
        {
            "id": "K003",
            "name": "指定廠牌須述明原因",
            "pattern": r"指定.*廠牌|限.*廠牌|限用",
            "negative_pattern": r"原因|理由|說明|因.*需求",
            "severity": "MEDIUM",
            "category": "校內規定",
            "suggestion": "依本校採購辦法第5條第4款，必須指定廠牌時，請購單位須述明原因。",
            "legal_basis": "康寧大學採購驗收辦法第5條第4款 (112年版)"
        },
        {
            "id": "K004",
            "name": "共同供應契約適用提示",
            "pattern": r"電腦|印表機|冷氣|事務機|影印機|伺服器|螢幕|筆電|投影機|冰箱|飲水機|辦公家具|公務車",
            "severity": "INFO",
            "category": "校內規定",
            "suggestion": "提醒：本項採購可能適用共同供應契約。依《共同供應契約實施辦法》規定：(1)適用機關為政府機關及其所屬機關(第5條)；(2)查核金額(5,000萬)以上不得使用(第6條)；(3)價格高於市場行情時不得使用(第9條)。私立學校使用補助款時可適用。",
            "legal_basis": "共同供應契約實施辦法第5、6、9條；康寧大學採購驗收辦法第5條第5款"
        },
        {
            "id": "K004a",
            "name": "共契查核金額限制",
            "pattern": r"5000萬|五千萬|50000000|查核金額",
            "severity": "HIGH",
            "category": "校內規定",
            "suggestion": "依《共同供應契約實施辦法》第6條第4項：「機關辦理查核金額以上之採購，不得利用本契約辦理訂購。但經上級機關核准者，不在此限。」查核金額為5,000萬元。",
            "legal_basis": "共同供應契約實施辦法第6條第4項"
        },
        {
            "id": "K004b",
            "name": "共契價格查核提醒",
            "pattern": r"共同供應|共契|台銀共契",
            "severity": "INFO",
            "category": "校內規定",
            "suggestion": "使用共同供應契約前，依《共同供應契約實施辦法》第9條規定，應先辦理市場查價。發現共契價格高於市場行情者，不得利用共契採購，並應通報訂約機關。",
            "legal_basis": "共同供應契約實施辦法第9條第3、4項"
        },
        {
            "id": "K004c",
            "name": "共契附加採購限制",
            "pattern": r"附加採購|安裝費|設定費|運送費|教育訓練|延長保固|軟體授權",
            "severity": "INFO",
            "category": "校內規定",
            "suggestion": "依《共同供應契約實施辦法》第6條第2項：附加採購應與訂購標的相關，且金額不得逾公告金額十分之一（15萬元）及訂購標的金額。15萬元以下可併電子訂購；逾15萬元應自行依法辦理招標。",
            "legal_basis": "共同供應契約實施辦法第6條第2項"
        },
        {
            "id": "K004d",
            "name": "高架作業安裝費用提示",
            "pattern": r"安裝費|高架|2公尺|二公尺|活電|活線|高處作業|吊掛|天花板|冷氣安裝|空調安裝|投影機安裝",
            "severity": "INFO",
            "category": "校內規定",
            "suggestion": "施工高度如屬「高架作業勞工保護措施標準」第3條所定義之高架作業（室內作業場所施工高度2公尺以上）或施工現場遇有需活電(線)作業者，其安裝費用得由立約商與訂購機關另議。注意：施工高度係以勞工站立位置與地板間之垂直距離計算，並非指產品安裝位置。",
            "legal_basis": "高架作業勞工保護措施標準第3條第2項第2款"
        },
        {
            "id": "K004e",
            "name": "冷氣機驗收文件提示",
            "pattern": r"冷氣|空調|窗型冷氣|分離式|變頻|冷氣能力|kW|冷凍噸",
            "severity": "INFO",
            "category": "校內規定",
            "suggestion": "冷氣機採購驗收注意事項：(1)冷氣能力71kW以下應附「商品驗證登錄書」或「檢驗合格證明文件」（國內產製/輸入商品合格證書）影本，不得以「商品型式認可證書」替代；(2)證書型號須與契約標的一致；(3)商品本體需貼有標檢局核發之檢驗標識，標識號碼應與證書一致。",
            "legal_basis": "共同供應契約-冷氣機契約規定"
        },
        {
            "id": "K004f",
            "name": "變頻多聯式空調驗收提示",
            "pattern": r"變頻多聯|多聯式|VRV|VRF|一對多|室內機.*室外機|室外機.*室內機",
            "severity": "HIGH",
            "category": "校內規定",
            "suggestion": "【重要】變頻多聯式空調系統採購，機關選購之「室內機」及「室外機」型號應登錄於同一張『商品驗證登錄書』或檢驗合格證明文件。驗收時請特別確認此項。",
            "legal_basis": "共同供應契約-冷氣機契約規定"
        },
        {
            "id": "K004g",
            "name": "省水標章產品驗收提示",
            "pattern": r"洗衣機|馬桶|省水|衛浴|便器|水龍頭|蓮蓬頭|沖水|單槽|雙槽|滾筒",
            "severity": "INFO",
            "category": "校內規定",
            "suggestion": "自107年4月1日起，洗衣機及馬桶等產品屬經濟部公告應具省水標章之設備。驗收時需附：(1)經濟部核發之「省水標章使用許可函」影本（須在有效期間內），或(2)列印公開於經濟部水利署省水標章管理系統之資料。並請確認產品本體或包裝是否標示省水標章圖樣。",
            "legal_basis": "省水標章管理辦法；共同供應契約-洗衣機契約規定"
        },
        {
            "id": "K004h",
            "name": "分批採購規避上限警告",
            "pattern": r"分批|分次|拆單|分開採購|分案|分筆",
            "severity": "CRITICAL",
            "category": "校內規定",
            "suggestion": "【嚴重警告】不得規避上限而分批訂購。將同一採購需求拆分為多筆訂單以規避金額限制，涉及違反政府採購法第14條「不得意圖規避本法之適用，分批辦理公告金額以上之採購」。",
            "legal_basis": "政府採購法第14條；共同供應契約實施辦法"
        },
        {
            "id": "K004i",
            "name": "共契價格查核警告",
            "pattern": r"市場行情|市價|比價|價格比較|查價",
            "severity": "HIGH",
            "category": "校內規定",
            "suggestion": "使用共同供應契約前應先辦理市場查價。依《共同供應契約實施辦法》第9條：「適用機關發現本契約價格高於市場行情者，不得利用本契約辦理採購，並應通報訂約機關。」",
            "legal_basis": "共同供應契約實施辦法第9條"
        },
        {
            "id": "K008",
            "name": "大陸廠牌資安風險",
            "pattern": r"海康|Hikvision|大華|Dahua|華為|Huawei|中興|ZTE|小米|Xiaomi|OPPO|Vivo|Realme|大疆|DJI|聯想|Lenovo|TP-Link|普聯|騰達|Tenda|海信|Hisense|榮耀|Honor|魅族|Meizu",
            "severity": "CRITICAL",
            "category": "資安風險",
            "suggestion": "⚠️ 偵測到大陸廠牌，依政府資通安全政策，機關不宜採購具資安疑慮之大陸廠牌產品。請改用其他廠牌或載明排除大陸製產品。",
            "legal_basis": "資通安全管理法、各機關對危害國家資通安全產品限制使用原則"
        },
        
        # ============================================================
        # 規格書完整性檢核 (參考中山大學、台灣大學規格書範本)
        # ============================================================
        {
            "id": "SPEC001",
            "name": "履約期限檢核",
            "pattern": r"履約|交貨|期限|天內|日內",
            "negative_pattern": r"日曆天|工作天|年.*月.*日|決標.*日|通知.*日",
            "severity": "MEDIUM",
            "category": "履約管理",
            "suggestion": "履約期限應明確載明「決標次日起○○日曆天內」或「○年○月○日前」，避免爭議。",
            "legal_basis": "採購契約要項第7點"
        },
        {
            "id": "SPEC002",
            "name": "驗收條件檢核",
            "pattern": r"驗收|測試|檢驗",
            "negative_pattern": r"驗收標準|驗收條件|測試方法|檢測標準|檢驗方式",
            "severity": "MEDIUM",
            "category": "履約管理",
            "suggestion": "應載明驗收條件及測試方法/檢測標準，以利驗收作業進行。",
            "legal_basis": "採購法第71條、採購契約要項第34點"
        },
        {
            "id": "SPEC003",
            "name": "保固期限檢核",
            "pattern": r"保固|warranty|維護保證",
            "negative_pattern": r"保固.*年|保固期限|保固.*月|年.*保固",
            "severity": "MEDIUM",
            "category": "履約管理",
            "suggestion": "應明確載明保固期限（如：自驗收合格日起○年）及保固範圍。",
            "legal_basis": "採購契約要項第16點"
        },
        {
            "id": "SPEC004",
            "name": "付款條件檢核",
            "pattern": r"付款|請款|撥款|結算",
            "negative_pattern": r"付款條件|付款方式|分期付款|一次付清|驗收後.*付",
            "severity": "LOW",
            "category": "履約管理",
            "suggestion": "建議載明付款條件（如：驗收合格後一次付清、分期付款比例等）。",
            "legal_basis": "採購契約要項第5點"
        },
        {
            "id": "SPEC005",
            "name": "大陸地區限制條款",
            "pattern": r"電腦|伺服器|網路|資通|監視|攝影|通訊|軟體|系統|資訊",
            "negative_pattern": r"大陸|陸資|陸製|中國大陸|不得.*大陸|禁止.*大陸|排除.*大陸|非.*大陸",
            "severity": "MEDIUM",
            "category": "資安規範",
            "suggestion": "資通訊設備採購建議載明「不得使用大陸地區產品」或「不允許供應大陸地區標的」，以符合資安規範。",
            "legal_basis": "資通安全管理法、各機關對危害國家資通安全產品限制使用原則"
        },
        {
            "id": "SPEC006",
            "name": "教育訓練條款",
            "pattern": r"系統|軟體|設備|儀器|機器",
            "negative_pattern": r"教育訓練|操作訓練|使用訓練|訓練.*小時|訓練.*次",
            "severity": "LOW",
            "category": "履約管理",
            "suggestion": "複雜設備或系統建議載明教育訓練需求（訓練時數、次數或人數）。",
            "legal_basis": "採購契約要項第14點"
        },
        {
            "id": "SPEC007",
            "name": "新品要求條款",
            "pattern": r"設備|儀器|機器|硬體|主機",
            "negative_pattern": r"新品|全新|出廠.*年內|年內出廠|非二手|非中古",
            "severity": "LOW",
            "category": "規格要求",
            "suggestion": "建議載明「履約標的須為交貨日期前1年內出廠之新品」，確保設備品質。",
            "legal_basis": "採購契約要項"
        },
        {
            "id": "SPEC008",
            "name": "尺寸容許差異",
            "pattern": r"尺寸|長度|寬度|高度|mm|cm|公分|公尺",
            "negative_pattern": r"±|容許|誤差|公差|以上|以下|範圍",
            "severity": "LOW",
            "category": "規格要求",
            "suggestion": "尺寸規格應明訂容許差異範圍（如±5mm），避免限制競爭或驗收爭議。",
            "legal_basis": "採購法第26條"
        },
        {
            "id": "SPEC009",
            "name": "履約保證金條款",
            "pattern": r"履約|保證金|押標金",
            "negative_pattern": r"履約保證金|保證金.*%|免繳.*保證金|無需.*保證金",
            "severity": "INFO",
            "category": "履約管理",
            "suggestion": "提醒：如有收取履約保證金之必要，應於招標文件載明金額或比例（通常為契約金額5%~10%）。",
            "legal_basis": "採購法第30條、押標金保證金暨其他擔保作業辦法"
        },
        {
            "id": "SPEC010",
            "name": "保險條款檢核",
            "pattern": r"工程|施工|安裝|運送|搬運",
            "negative_pattern": r"保險|投保|險.*責任|責任險|意外險",
            "severity": "LOW",
            "category": "履約管理",
            "suggestion": "涉及施工、安裝或運送之採購，建議載明廠商應投保相關責任保險。",
            "legal_basis": "採購契約要項第17點"
        },
        {
            "id": "SPEC011",
            "name": "智慧財產權條款",
            "pattern": r"軟體|程式|系統開發|客製化|設計",
            "negative_pattern": r"智慧財產|著作權|授權|原始碼|所有權歸屬",
            "severity": "MEDIUM",
            "category": "權利歸屬",
            "suggestion": "涉及軟體開發或設計之採購，應載明智慧財產權歸屬及授權範圍。",
            "legal_basis": "採購契約要項第18點、著作權法"
        },
        {
            "id": "SPEC012",
            "name": "個資保密條款",
            "pattern": r"個人資料|個資|病歷|學籍|成績|名冊",
            "negative_pattern": r"保密|機密|隱私|個資法|保密切結|保密責任",
            "severity": "HIGH",
            "category": "資安規範",
            "suggestion": "涉及個人資料處理之採購，應載明廠商保密責任並要求簽署保密切結書。",
            "legal_basis": "個人資料保護法、採購契約要項第19點"
        },
        {
            "id": "SPEC013",
            "name": "後續擴充條款",
            "pattern": r"擴充|增購|追加|選購",
            "negative_pattern": r"後續擴充|保留.*擴充|擴充.*權利|不超過.*%",
            "severity": "INFO",
            "category": "契約管理",
            "suggestion": "如需保留後續擴充權利，應於招標文件載明，依法不得超過原契約金額50%。",
            "legal_basis": "採購法第22條第1項第7款"
        },
        {
            "id": "SPEC014",
            "name": "減價收受條款",
            "pattern": r"瑕疵|不符|缺失|減價",
            "negative_pattern": r"減價收受|扣款|減價.*%|不符.*扣",
            "severity": "INFO",
            "category": "履約管理",
            "suggestion": "建議載明減價收受之條件及扣款比例，以利處理輕微不符情形。",
            "legal_basis": "採購法第72條"
        },
        {
            "id": "SPEC015",
            "name": "逾期罰則條款",
            "pattern": r"逾期|延遲|遲延|違約",
            "negative_pattern": r"逾期.*罰|罰款|違約金|每日.*‰|千分之",
            "severity": "MEDIUM",
            "category": "履約管理",
            "suggestion": "應載明逾期違約金計算方式（如：每逾1日按契約價金千分之一計罰）。",
            "legal_basis": "採購契約要項第13點"
        },
        
        # ============================================================
        # 廠商資格檢核 (依據投標廠商資格認定標準)
        # ============================================================
        {
            "id": "QUAL001",
            "name": "營造業資格提示",
            "pattern": r"工程|施工|新建|增建|改建|修繕|拆除",
            "negative_pattern": r"營造業|綜合營造|土木包工|承攬工程手冊",
            "severity": "INFO",
            "category": "廠商資格",
            "suggestion": "營繕工程應要求廠商具備營造業資格（甲/乙/丙等綜合營造業或土木包工業），並檢附承攬工程手冊及營造業登記證。",
            "legal_basis": "營造業法第4、7條"
        },
        {
            "id": "QUAL002",
            "name": "室內裝修業資格提示",
            "pattern": r"室內裝修|裝潢|隔間|天花板|輕隔間",
            "negative_pattern": r"室內裝修業|裝修業登記證",
            "severity": "INFO",
            "category": "廠商資格",
            "suggestion": "室內裝修工程應要求廠商具備室內裝修業登記證。",
            "legal_basis": "建築物室內裝修管理辦法第5、10條"
        },
        {
            "id": "QUAL003",
            "name": "冷凍空調業資格提示",
            "pattern": r"冷凍|空調|冷氣.*安裝|冰水主機",
            "negative_pattern": r"冷凍空調業|空調業登記證",
            "severity": "INFO",
            "category": "廠商資格",
            "suggestion": "冷凍空調工程應要求廠商具備冷凍空調業登記證（依工程規模分特/甲/乙/丙等）。",
            "legal_basis": "冷凍空調業管理條例第5、9條"
        },
        {
            "id": "QUAL004",
            "name": "電器承裝業資格提示",
            "pattern": r"電氣工程|配電|用電設備|高低壓",
            "negative_pattern": r"電器承裝業|承裝業登記證",
            "severity": "INFO",
            "category": "廠商資格",
            "suggestion": "電器工程應要求廠商具備電器承裝業登記證（甲專/甲/乙/丙級）。",
            "legal_basis": "電器承裝業管理規則第3、4條"
        },
        {
            "id": "QUAL005",
            "name": "消防設備業資格提示",
            "pattern": r"消防|滅火|偵煙|灑水|火警",
            "negative_pattern": r"消防設備.*證|消防設備師|消防設備士",
            "severity": "INFO",
            "category": "廠商資格",
            "suggestion": "消防設備工程應要求廠商檢附消防設備師/士證書。",
            "legal_basis": "消防法第7條"
        },
        {
            "id": "QUAL006",
            "name": "保全業資格提示",
            "pattern": r"保全|警衛|駐衛|門禁管理",
            "negative_pattern": r"保全業|保全業法",
            "severity": "INFO",
            "category": "廠商資格",
            "suggestion": "保全服務應要求廠商具備保全業許可，並依保全業法規定辦理。",
            "legal_basis": "保全業法第3條"
        },
        {
            "id": "QUAL007",
            "name": "廢棄物清除業資格提示",
            "pattern": r"廢棄物|垃圾清運|清除|資源回收",
            "negative_pattern": r"廢棄物清除許可證|清除許可|處理許可",
            "severity": "INFO",
            "category": "廠商資格",
            "suggestion": "廢棄物清除處理應要求廠商檢附廢棄物清除/處理許可證（分甲/乙/丙級）。",
            "legal_basis": "廢棄物清理法、公民營廢棄物清除處理機構許可管理辦法"
        },
        {
            "id": "QUAL008",
            "name": "旅行業資格提示",
            "pattern": r"旅遊|旅行|出國|國外參訪|遊學",
            "negative_pattern": r"旅行業執照|綜合旅行業|甲種旅行業",
            "severity": "INFO",
            "category": "廠商資格",
            "suggestion": "旅行服務應要求廠商檢附旅行業執照（國外需綜合或甲種旅行業）。",
            "legal_basis": "旅行業管理規則第3條"
        },
        {
            "id": "QUAL009",
            "name": "醫療器材業資格提示",
            "pattern": r"醫療器材|醫材|血壓計|輪椅|病床",
            "negative_pattern": r"藥商許可|醫療器材.*許可|藥商執照",
            "severity": "MEDIUM",
            "category": "廠商資格",
            "suggestion": "醫療器材採購應要求廠商檢附藥商許可執照。",
            "legal_basis": "藥事法第14、27、40條"
        },
        {
            "id": "QUAL010",
            "name": "遊覽車客運業資格提示",
            "pattern": r"遊覽車|租車.*駕駛|校外教學.*車|畢業旅行.*車",
            "negative_pattern": r"汽車運輸業|遊覽車客運|營業執照",
            "severity": "INFO",
            "category": "廠商資格",
            "suggestion": "遊覽車租用應要求廠商檢附汽車運輸業營業執照。",
            "legal_basis": "公路法第34條、汽車運輸業管理規則"
        },
    ]
    
    _compiled_rules = None
    
    @classmethod
    def get_rules(cls) -> List[dict]:
        """取得原始規則資料"""
        return cls._RULES_RAW.copy()
    
    @classmethod
    @lru_cache(maxsize=1)
    def get_compiled_rules(cls) -> List[dict]:
        """取得預編譯的規則 (含正則表達式)"""
        if cls._compiled_rules is None:
            from models.data_models import Severity
            
            cls._compiled_rules = []
            for rule in cls._RULES_RAW:
                compiled = {
                    "id": rule["id"],
                    "name": rule["name"],
                    "pattern": re.compile(rule["pattern"], re.IGNORECASE),
                    "severity": Severity[rule["severity"]],
                    "category": rule["category"],
                    "suggestion": rule["suggestion"],
                    "legal_basis": rule.get("legal_basis", ""),
                    "budget_threshold": rule.get("budget_threshold"),
                }
                if rule.get("negative_pattern"):
                    compiled["negative_pattern"] = re.compile(
                        rule["negative_pattern"], re.IGNORECASE
                    )
                cls._compiled_rules.append(compiled)
        
        return cls._compiled_rules
    
    @classmethod
    def load_from_yaml(cls, filepath: str) -> bool:
        """從 YAML 檔案載入規則 (可選功能)"""
        if not YAML_AVAILABLE:
            return False
        
        if not os.path.exists(filepath):
            return False
        
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f)
            
            if "rules" in data:
                cls._RULES_RAW = data["rules"]
                cls._compiled_rules = None  # 清除快取
                cls.get_compiled_rules.cache_clear()
                return True
        except Exception:
            pass
        
        return False


class TemplateDatabase:
    """規格書範本資料庫"""
    
    TEMPLATES = {
        "💻 財物：桌上型電腦 (共契規範)": {
            "category": "財物",
            "budget_hint": 500000,
            "required_documents": ["出廠證明", "原廠保證書", "安全認證(BSMI)", "節能標章", "保固書", "使用手冊"],
            "content": """一、品項名稱：桌上型個人電腦 (含螢幕)
二、數量：10 組
三、規格需求：
(一) 處理器：Intel Core i5 第12代 (含) 以上，或 AMD Ryzen 5 5000系列 (含) 以上，或同等級產品。
(二) 記憶體：16GB DDR4 (含) 以上，支援擴充至 32GB。
(三) 儲存裝置：512GB M.2 NVMe SSD (含) 以上。
(四) 作業系統：Windows 11 Pro 64位元正版授權 (需具大量授權相容性)。
(五) 螢幕：24吋 (含) 以上 IPS 或 VA 面板，解析度 FHD (1920x1080) 以上，具 HDMI 及 DisplayPort 介面。
(六) 其他：內建有線網路卡 (Gigabit)、USB 3.0 埠 ×4 以上、符合 BSMI 及節能標章認證。

四、保固服務：
(一) 主機：3年 (含) 以上到府人工及零件保固。
(二) 螢幕：3年 (含) 以上人工及零件保固。
(三) 保固期間提供免費故障叫修服務，應於通報後次工作日 (含) 內完成維修或提供備機。

五、其他條件：
(一) 優先採購具環保標章、節能標章之產品。
(二) 得標廠商需提供免費到校安裝、系統設定及舊機回收服務。
(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "💻 財物：筆記型電腦 (教學/行政用)": {
            "category": "財物",
            "budget_hint": 800000,
            "required_documents": ["出廠證明", "原廠保證書", "安全認證(BSMI)", "節能標章", "保固書", "使用手冊"],
            "content": """一、品項名稱：筆記型電腦
二、數量：20 台
三、規格需求：
(一) 處理器：Intel Core i5 第12代 (含) 以上，或 AMD Ryzen 5 5000系列 (含) 以上，或同等級產品。
(二) 記憶體：16GB DDR4 (含) 以上，支援擴充至 32GB 以上。
(三) 儲存裝置：512GB M.2 NVMe SSD (含) 以上。
(四) 顯示螢幕：14吋 (含) 以上 IPS 面板，解析度 FHD (1920x1080) 以上，亮度 300 nits 以上。
(五) 作業系統：Windows 11 Pro 64位元正版授權。
(六) 電池續航：一般使用模式 8 小時 (含) 以上。
(七) 重量：含電池 1.6 公斤 (含) 以下。
(八) 連接埠：USB Type-C (支援 PD 充電及視訊輸出) ×1 以上、USB 3.0 Type-A ×2 以上、HDMI ×1、3.5mm 耳麥孔。
(九) 無線網路：Wi-Fi 6 (802.11ax) 及 Bluetooth 5.0 (含) 以上。
(十) 視訊鏡頭：HD 720p (含) 以上，具實體隱私遮蔽功能。
(十一) 其他：背光鍵盤、指紋辨識或 Windows Hello 臉部辨識。
(十二) 安規認證：符合 BSMI、節能標章認證。

四、保固服務：
(一) 全機保固：3年 (含) 以上到府人工及零件保固。
(二) 電池保固：1年 (含) 以上。
(三) 保固期間提供免費故障叫修服務，應於通報後次工作日 (含) 內完成維修或提供備機。

五、其他條件：
(一) 以上規格含同等品以上。
(二) 優先採購具環保標章、節能標章之產品。
(三) 得標廠商需提供免費到校安裝、系統設定服務。
(※ 履約條款請由左側「插入規格書」按鈕產生)
(五) 每台需附原廠筆電包及滑鼠。"""
        },

        "📽️ 財物：教學用投影機 (高流明)": {
            "category": "財物",
            "budget_hint": 600000,
            "required_documents": ["出廠證明", "原廠保證書", "安全認證(BSMI)", "環保標章", "保固書", "使用手冊"],
            "content": """一、採購名稱：多媒體教學投影機更新
二、數量：15 台
三、主要規格：
(一) 投影技術：3LCD 或 DLP 雷射光源 (無汞環保)。
(二) 亮度：白色/彩色亮度皆須達 4,000 流明 (含) 以上。
(三) 解析度：真實解析度 WUXGA (1920x1200) 或 Full HD 以上。
(四) 光源壽命：一般模式 20,000 小時 (含) 以上。
(五) 介面：具備 HDMI x2、VGA、RJ-45 (網路控制)、USB 供電。
(六) 功能：具備自動梯形修正、四角修正功能。

四、保固與服務：
(一) 全機提供 3 年 (含) 以上保固 (含光源)。
(二) 投標時需提供原廠型錄，並標示規格位置。
(三) 含舊機拆除及新機吊掛安裝 (含線材與測試)。

五、其他條件：
(一) 以上規格含同等品以上。
(二) 優先採購具環保標章、節能標章之產品。
(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "🏥 財物：醫療設備採購": {
            "category": "財物",
            "budget_hint": 2000000,
            "required_documents": ["出廠證明", "原廠保證書", "合格證明", "檢驗報告", "校正報告", "保固書", "使用手冊", "教育訓練文件"],
            "doc_other_text": "衛福部醫療器材許可證\n操作人員訓練證明",
            "content": """一、品項名稱：○○醫療設備
二、數量：1 組
三、規格需求：
(一) 基本規格：[依實際需求填寫]
(二) 安全認證：須具備衛生福利部醫療器材許可證。
(三) 電氣安全：符合 IEC 60601-1 醫療電氣設備安全標準或同等品。
(四) 介面語言：支援繁體中文操作介面。

四、安裝測試：
(一) 得標廠商負責運送、安裝、測試及教育訓練。
(二) 安裝完成後須進行功能測試，並出具測試報告。
(三) 提供至少 2 次教育訓練，每次 2 小時以上。

五、保固服務：
(一) 保固期間：驗收合格次日起 ○ 年。
(二) 保固範圍：含人工、零件及耗材 (消耗性耗材除外)。
(三) 故障叫修：接獲通報後 24 小時內派員處理。
(四) 定期保養：每年至少 2 次預防性保養。

六、文件交付：
(一) 原廠操作手冊 (中文版)
(二) 維修保養手冊
(三) 醫療器材許可證影本
(四) 原廠保固證明書

七、其他：
(一) 報價須含五年備品供應承諾書。
(二) 投標廠商須為原廠授權經銷商或代理商。"""
        },

        "✈️ 勞務：海外教育參訪 (機票住宿)": {
            "category": "勞務",
            "budget_hint": 1500000,
            "required_documents": ["保固書"],
            "doc_other_text": "旅行業執照影本\n旅遊平安險保單\n行程表",
            "content": """一、案名：○○系所日本東京教育參訪團
二、參訪期間：預定 114 年 ○ 月 ○ 日至 ○ 月 ○ 日，共 ○ 天 ○ 夜
三、預估人數：師生共 30 人

四、服務需求：
(一) 機票：
1. 優先搭乘本國籍航空公司 (華航、長榮、星宇) 經濟艙班機。
2. 如本國籍航空無適當航班或機位，始得搭乘外籍航空，並應於報價單載明理由。
3. 含兩地機場稅、燃油附加費及 20 公斤 (含) 以上託運行李。

(二) 住宿：
1. 四星級 (含) 以上飯店或同等級旅館，每人每晚單人床位。
2. 飯店地點距地鐵或 JR 車站步行 10 分鐘 (含) 內。
3. 含每日早餐。

(三) 保險：
1. 每人投保新台幣 500 萬元 (含) 以上旅遊平安險。
2. 附加海外突發疾病醫療保險 50 萬元 (含) 以上。
3. 附加海外急難救助服務。

(四) 其他服務：
1. 全程安排中文或日文領隊隨團服務。
2. 機場至飯店之接送交通。
3. 代辦出入境相關文件 (如需要)。

五、廠商資格：
(一) 經交通部觀光署核准之綜合旅行業或甲種旅行業。
(二) 最近三年內曾承辦政府機關或學校海外參訪團實績者優先。

六、履約事項：
(一) 得標後 7 日內召開行前說明會。
(二) 提供每位團員詳細行程表、注意事項及緊急聯絡方式。"""
        },

        "🧹 勞務：校園清潔維護委外": {
            "category": "勞務",
            "budget_hint": 2000000,
            "required_documents": ["保固書"],
            "doc_other_text": "派駐人員名冊\n勞健保投保證明\n責任險保單",
            "content": """一、案名：114 年度校園清潔維護勞務委外
二、履約期間：自決標次日起至 114 年 12 月 31 日止

三、服務範圍：
(一) 行政大樓 1-5 樓公共區域 (走廊、樓梯、廁所、會議室)
(二) 戶外廣場及人行步道
(三) 總面積約 ○○○○ 平方公尺

四、人力需求：
(一) 每日派駐清潔人員 2 名，服務時間 08:00-17:00。
(二) 人員應具 6 個月以上清潔實務經驗。
(三) 廠商應自備清潔所需之機具、耗材及人員防護裝備。

五、工作項目：
(一) 每日工作：地板清掃拖拭、垃圾清運、廁所清潔消毒、門窗擦拭。
(二) 每週工作：樓梯間深度清潔、玻璃擦拭、廁所設備保養。
(三) 每月工作：地板打蠟 (大理石區域)、水溝清理、高處除塵。

六、驗收標準：
(一) 地板無明顯髒汙、積水或異物。
(二) 廁所無異味，設備運作正常。
(三) 垃圾當日清運完畢，無堆積。
(四) 機關得不定期抽查，連續兩次不合格得終止契約。

七、勞工權益保障：
(一) 廠商應依法為派駐人員投保勞工保險及全民健康保險。
(二) 派駐人員薪資不得低於基本工資。
(三) 廠商應為派駐人員投保意外險 100 萬元以上。

八、其他：
(一) 廠商應指定專責督導人員，並提供 24 小時緊急聯絡電話。
(二) 如遇颱風、地震等天災，應配合機關指示進行緊急清理。"""
        },

        "🛡️ 勞務：校園駐警保全服務": {
            "category": "勞務",
            "budget_hint": 3500000,
            "content": """一、案名：114 年度校園駐警保全服務委外
二、履約期間：自 114 年 1 月 1 日起至 114 年 12 月 31 日止，共 12 個月。

三、服務範圍：
(一) 校本部：○○市○○區○○路○號
(二) 服務時間：全年 24 小時，含例假日及國定假日。
(三) 崗哨配置：
    1. 大門崗哨：24 小時，每班 1 人。
    2. 夜間巡邏：22:00-06:00，每班 1 人。
    3. 共需派駐保全人員 4 名以上 (含輪休替補人力)。

四、服務內容：
(一) 門禁管制：
    1. 人員進出管制、訪客登記及換證。
    2. 車輛進出管制及停車指揮。
    3. 非上班時段之門禁管理。
(二) 安全巡邏：
    1. 依規定路線及時間執行巡邏勤務。
    2. 重點區域 (機房、實驗室、財務室) 加強巡視。
    3. 巡邏紀錄應以電子巡邏系統簽到。
(三) 緊急應變：
    1. 發現可疑人事物立即通報處理。
    2. 協助處理校園緊急事件 (火災、地震、入侵等)。
    3. 配合校方進行防災演練。
(四) 其他勤務：
    1. 代收郵件、包裹。
    2. 協助校園活動之交通指揮及秩序維護。
    3. 配合機關臨時交辦事項。

五、人員資格：
(一) 派駐人員應領有合格保全人員證照。
(二) 無犯罪紀錄 (需提供警察刑事紀錄證明)。
(三) 年齡 65 歲以下，身體健康足以勝任勤務。
(四) 具基本電腦操作能力。
(五) 派駐前應完成職前訓練 16 小時以上。

六、廠商資格：
(一) 領有內政部核發之保全業許可證。
(二) 投保保全業責任保險，每一事故保險金額新台幣 1,000 萬元以上。
(三) 最近 3 年內曾承辦政府機關或學校保全服務實績。

七、勞工權益保障：
(一) 廠商應依法為派駐人員投保勞工保險及全民健康保險。
(二) 派駐人員薪資不得低於基本工資，加班費依勞基法規定辦理。
(三) 派駐人員每月工時不得超過勞基法規定上限。
(四) 廠商應為派駐人員投保意外險 300 萬元及醫療險 30 萬元以上。

八、設備需求：
(一) 廠商應免費提供電子巡邏系統及相關設備。
(二) 派駐人員應配備無線電對講機、手電筒、哨子等勤務裝備。
(三) 制服由廠商提供，應整齊清潔。

九、履約管理：
(一) 廠商應指定專責督導人員，每月至少到校督勤 2 次。
(二) 每月提供勤務報表及異常事件報告。
(三) 機關得不定期抽查勤務執行情形。
(四) 派駐人員異動應事先報請機關同意。

十、違約處理：
(一) 派駐人員曠職或遲到早退，每次扣款新台幣 1,000 元。
(二) 未依規定路線或時間巡邏，每次扣款新台幣 500 元。
(三) 連續 3 次重大缺失，機關得終止契約。"""
        },

        "🚛 勞務：垃圾定期清運服務": {
            "category": "勞務",
            "budget_hint": 600000,
            "content": """一、案名：114 年度校園垃圾清運服務委外
二、履約期間：自 114 年 1 月 1 日起至 114 年 12 月 31 日止，共 12 個月。

三、服務範圍：
(一) 清運地點：○○校區 (○○市○○區○○路○號)
(二) 垃圾子車放置點：共 ○ 處 (詳附件位置圖)
(三) 預估垃圾量：每月約 ○○ 公噸

四、清運項目：
(一) 一般垃圾：生活垃圾、落葉、紙類等可焚化廢棄物。
(二) 資源回收物：依環保署規定分類，含紙類、塑膠、金屬、玻璃等。
(三) 廚餘：生、熟廚餘分開收運。
(四) 巨大垃圾：傢俱、床墊等大型廢棄物 (依機關通知不定期清運)。

五、清運頻率：
(一) 一般垃圾：每週 ○ 次 (星期一、三、五)，上午 7:00 前完成。
(二) 資源回收：每週 ○ 次 (星期二、四)，上午 7:00 前完成。
(三) 廚餘：每日 1 次，下午 5:00 前完成。
(四) 巨大垃圾：依機關通知，於通知後 3 日內清運。
(五) 國定假日及颱風天順延，或依機關通知調整。

六、服務要求：
(一) 清運車輛應保持整潔，並具有效之車輛檢驗合格證明。
(二) 清運作業時應避免垃圾掉落、污水滲漏，維護環境整潔。
(三) 垃圾子車清運後應歸位並保持周邊清潔。
(四) 清運人員應穿著整齊，配戴識別證。
(五) 廠商應設置 24 小時聯絡電話，以利機關緊急聯繫。

七、廢棄物處理：
(一) 一般垃圾應送至合法焚化廠或掩埋場處理。
(二) 資源回收物應送至合法回收處理機構。
(三) 廚餘應送至合法廚餘處理場。
(四) 廠商應提供每月清運及處理紀錄 (含處理場簽收單據)。
(五) 處理方式應符合廢棄物清理法及相關環保法規。

八、廠商資格：
(一) 領有主管機關核發之廢棄物清除許可證 (含一般廢棄物)。
(二) 清運車輛應為公司自有或長期租賃，並具有效牌照。

九、勞工權益保障：
(一) 廠商應依法為清運人員投保勞工保險及全民健康保險。
(二) 清運人員薪資不得低於基本工資。
(三) 廠商應提供清運人員必要之防護裝備 (手套、反光背心等)。

十、履約管理：
(一) 廠商應於每月 5 日前提送上月清運紀錄及統計報表。
(二) 機關得不定期派員查核清運作業。
(三) 未依規定時間清運，每次扣款新台幣 500 元。
(四) 垃圾掉落或污水滲漏經查證屬實，每次扣款新台幣 1,000 元。
(五) 連續 3 次重大缺失，機關得終止契約。

十一、付款方式：
(一) 按月計價，每月 5 日前提送請款文件。
(二) 機關審核後於 30 日內付款。"""
        },

        "🛗 勞務：電梯保養維護服務": {
            "category": "勞務",
            "budget_hint": 480000,
            "content": """一、案名：114 年度電梯設備保養維護委外
二、履約期間：自 114 年 1 月 1 日起至 114 年 12 月 31 日止，共 12 個月。

三、保養標的：
(一) 保養地點：○○大樓 (○○市○○區○○路○號)
(二) 電梯數量：共 ○ 部
(三) 電梯規格：
    1. 客梯 ○ 部：○○廠牌，載重 ○○ 公斤，停靠 ○ 層樓。
    2. 貨梯 ○ 部：○○廠牌，載重 ○○ 公斤，停靠 ○ 層樓。
    3. 無乘客運送 (身障電梯) ○ 部。

四、保養項目：
(一) 每月定期保養：
    1. 機械室：主機、控制盤、調速機、限速器等檢查保養。
    2. 車廂：門機構、安全裝置、照明通風、緊急對講機等。
    3. 升降路：導軌、鋼索、配重、緩衝器等檢查潤滑。
    4. 各樓層：門機構、門鎖、指示燈、呼叫按鈕等。
(二) 每季定期檢查：
    1. 安全裝置功能測試。
    2. 鋼索磨耗量測。
    3. 煞車系統測試。
(三) 年度檢查：
    1. 配合建管單位年度安全檢查。
    2. 提供年度檢查申報所需文件。

五、服務要求：
(一) 每月保養至少 ○ 次，每次保養應填寫保養紀錄表。
(二) 保養時間以非上班時段為原則，如需於上班時間保養應事先通知。
(三) 保養作業應設置警示標誌，確保使用者安全。
(四) 保養完成後應清潔機房及電梯車廂。

六、故障維修：
(一) 24 小時全年無休故障報修專線：____________
(二) 一般故障：接獲通報後 2 小時內到場處理。
(三) 人員乘困：接獲通報後 30 分鐘內到場處理。
(四) 維修零件：
    1. 屬正常保養範圍之零件 (如油品、燈管、保險絲等) 由廠商負擔。
    2. 非正常損耗之零件 (如主機、控制盤、鋼索等) 另行報價。

七、廠商資格：
(一) 領有電梯升降設備相關技術士證照，或僱用領有該證照人員。
(二) 具電梯保養維護實績，最近 3 年內曾承辦同類型案件。
(三) 投保公共意外責任險，每一事故保險金額 500 萬元以上。

八、勞工權益保障：
(一) 廠商應依法為保養人員投保勞工保險及全民健康保險。
(二) 保養人員應配戴安全防護具，高處作業應有安全措施。

九、履約管理：
(一) 廠商應指定專責人員擔任聯絡窗口。
(二) 每月提送保養紀錄表及故障維修紀錄。
(三) 未依約定時間保養，每次扣款新台幣 1,000 元。
(四) 故障維修逾時到場，每次扣款新台幣 500 元。
(五) 因保養不當致設備損壞，廠商應負修復責任。

十、安全檢查：
(一) 配合主管機關年度安全檢查，提供必要文件及協助。
(二) 安全檢查費用由機關另行支付，不含於本契約。
(三) 檢查不合格項目之改善，屬正常保養範圍者由廠商負責。

十一、付款方式：
(一) 按月計價，每月保養完成後提送請款文件。
(二) 機關審核後於 30 日內付款。
(三) 維修零件另行報價核定後請款。"""
        },

        "🖥️ 資訊：系統開發建置案": {
            "category": "資訊",
            "budget_hint": 3000000,
            "required_documents": ["測試紀錄", "保固書", "使用手冊", "教育訓練文件"],
            "doc_other_text": "系統分析設計文件\n原始碼及資料庫結構文件\n系統管理手冊\n弱點掃描報告\n原始碼檢測報告",
            "content": """一、案名：○○管理系統開發建置案
二、履約期間：(※ 請由左側設定交貨天數後點擊「插入規格書」)

三、系統功能需求：
(一) 使用者管理：帳號建立、權限設定、登入紀錄。
(二) 資料管理：新增、修改、刪除、查詢、匯出。
(三) 報表功能：依條件產製統計報表，支援 PDF/Excel 匯出。
(四) 系統管理：參數設定、操作紀錄、備份還原。

四、技術規格：
(一) 前端：響應式網頁設計 (RWD)，支援主流瀏覽器 (Chrome、Edge、Firefox)。
(二) 後端：採用主流程式語言及框架，資料庫使用關聯式資料庫。
(三) 效能：同時上線人數 100 人，系統回應時間 3 秒內。
(四) 相容性：支援與機關現有系統介接 (提供 API)。

五、資訊安全：
(一) 通過弱點掃描檢測，修補中高風險弱點。
(二) 通過原始碼檢測，無中高風險漏洞。
(三) 系統上線前完成滲透測試。
(四) 符合機關資安等級要求之相關措施。

六、智慧財產權歸屬：
(一) 本案客製開發之系統原始碼歸機關所有。
(二) 廠商應於驗收時交付完整原始碼及技術文件。
(三) 機關有權自行或委託第三方維護修改。

七、保固與維護：
(一) 免費保固期間：驗收合格次日起 1 年。
(二) 保固期間免費提供系統錯誤修正及諮詢服務。
(三) 重大錯誤 (系統無法運作) 應於 4 小時內回應，24 小時內修復或提供替代方案。

八、交付文件：
(一) 系統分析設計文件
(二) 使用者操作手冊
(三) 系統管理手冊
(四) 原始碼及資料庫結構文件
(五) 教育訓練教材"""
        },

        "🔧 工程：辦公室裝修工程": {
            "category": "工程",
            "budget_hint": 5000000,
            "required_documents": ["合格證明", "檢驗報告", "測試紀錄", "保固書"],
            "doc_other_text": "建材出廠證明\n施工計畫書\n竣工圖\n消防安全設備檢查表",
            "content": """一、案名：○○大樓 ○樓辦公室裝修工程
二、工程地點：○○市○○區○○路○號
三、履約期限：(※ 請由左側設定交貨天數後點擊「插入規格書」)

四、工程範圍：
(一) 拆除工程：既有隔間、天花板、地板拆除
(二) 泥作工程：地坪整平、牆面修補
(三) 水電工程：電力配線、照明設備、給排水管線
(四) 空調工程：分離式冷氣安裝 ○ 組
(五) 裝修工程：輕隔間、天花板、塑膠地板、油漆粉刷
(六) 雜項工程：門窗更換、標示系統

五、材料規格：
(一) 各項材料應符合 CNS 國家標準或同等以上品質。
(二) 廠商得提出同等品送機關審核，經核准後始得使用。
(三) 進口材料應檢附原產地證明及檢驗報告。

六、職業安全衛生：
(一) 廠商應依「營造安全衛生設施標準」辦理安全衛生事項。
(二) 安全衛生費用已編列於契約價金內，約佔總價 2.5%。
(三) 施工期間如有危險性機械設備，應依規定檢查合格後使用。
(四) 施工人員應配戴安全帽及必要防護具。

七、環境保護：
(一) 施工期間之噪音、粉塵應有適當防制措施。
(二) 營建廢棄物應依法清運至合格處理場所。
(三) 廠商應提供廢棄物流向證明文件。

八、保固：
(一) 全部工程保固期限：驗收合格次日起 1 年。
(二) 防水工程保固期限：驗收合格次日起 3 年。
(三) 保固期間因施工不良所致損壞，廠商應免費修復。"""
        },

        "🧯 工程：消防設備更新工程": {
            "category": "工程",
            "budget_hint": 2000000,
            "content": """一、案名：○○大樓消防設備更新工程
二、工程地點：○○市○○區○○路○號
三、履約期限：(※ 請由左側設定交貨天數後點擊「插入規格書」)

四、工程範圍：
(一) 火警自動警報設備：
    1. 火警受信總機更新 1 台 (P型或R型，迴路數依現場需求)。
    2. 偵煙式探測器更新 ○○ 只。
    3. 定溫式探測器更新 ○○ 只。
    4. 手動報警機更新 ○○ 只。
    5. 火警標示燈更新 ○○ 只。
    6. 火警警鈴更新 ○○ 只。
(二) 滅火設備：
    1. 室內消防栓箱體檢修或更新 ○○ 組。
    2. 消防水帶更新 (口徑 1.5 吋或 2 吋) ○○ 條。
    3. 瞄子更新 ○○ 支。
    4. ABC 乾粉滅火器 (10型) 更新 ○○ 支。
(三) 避難逃生設備：
    1. 出口標示燈更新 ○○ 具。
    2. 避難方向指示燈更新 ○○ 具。
    3. 緊急照明燈更新 ○○ 具。
(四) 配管配線工程：
    1. 既有線路檢測及修復。
    2. 新增迴路配管配線。
    3. 耐熱電線 (依消防法規規定)。

五、材料規格：
(一) 所有消防設備應符合內政部消防署型式認可，並貼有合格標示。
(二) 探測器應具消防署個別認可。
(三) 滅火器應符合 CNS 1387 國家標準。
(四) 緊急照明燈蓄電池容量應達 30 分鐘以上。
(五) 以上規格含同等品以上。

六、施工規定：
(一) 開工前提送施工計畫書、品質計畫書及施工時程表。
(二) 施工期間應維持原有消防設備功能，如需暫停應事先通報。
(三) 施工應避免影響機關正常作業，必要時配合夜間或假日施工。
(四) 每日施工完畢應清理現場，維持環境整潔。
(五) 施工產生之廢棄物應依法清運至合格處理場所，並提供清運證明。

七、職業安全衛生：
(一) 廠商應依「營造安全衛生設施標準」辦理。
(二) 安全衛生費用已編列於契約價金內。
(三) 高處作業 (2公尺以上) 應設置安全防護措施。
(四) 施工人員應配戴安全帽及必要防護具。

八、驗收標準：
(一) 火警受信總機功能測試：各迴路正常動作、警報輸出正常。
(二) 探測器動作測試：以標準測試器測試，應於規定時間內動作。
(三) 滅火器檢查：藥劑量、壓力錶指示、安全插銷等符合規定。
(四) 避難設備測試：照明亮度、電池容量符合法規標準。
(五) 提送竣工圖說、設備測試報告及操作手冊。

九、竣工檢測：
(一) 竣工後應辦理消防設備綜合檢測。
(二) 提送消防設備測試報告書。
(三) 協助機關向消防主管機關申報檢修。

十、付款方式：
(一) 驗收合格後，廠商檢具發票及相關文件，機關於 30 日內辦理付款。
(二) 如有分期付款，依契約約定辦理。

十一、工程保險：
(一) 廠商應於開工前投保營造綜合保險，保險期間涵蓋施工期間。
(二) 保險金額不低於契約金額。
(三) 保險單應載明機關為共同被保險人。

十二、保固：
(一) 全部工程保固期限：驗收合格次日起 2 年。
(二) 保固期間設備故障，廠商應於通知後 24 小時內派員處理。
(三) 保固期間每半年辦理 1 次預防性檢測。

十三、應備文件：
(一) 消防設備型式認可書及個別認可證明。
(二) 消防設備出廠證明。
(三) 施工前後照片 (含隱蔽部分)。
(四) 消防設備配置圖及系統圖 (竣工圖)。
(五) 設備操作維護手冊。

十四、廠商資格：
(一) 領有消防設備師或消防設備士證照，或僱用領有該證照人員。
(二) 最近 3 年內曾承辦消防設備工程實績。"""
        },

        # ============ 共同供應契約範本 (LP5-114035 二手影印機租賃) ============
        "🖨️ 共契：二手影印機租賃-雷射黑白 (第1組)": {
            "category": "資訊設備類",
            "budget_hint": 50000,
            "required_documents": ["出廠證明", "保固書"],
            "content": """一、品項名稱：二手影印機租賃（雷射黑白數位式）
二、數量：___台
三、租賃期間：___個月
四、共同供應契約資訊：
    契約編號：LP5-114035
    契約期間：114年12月05日起至115年11月30日止
    組別：第1組（雷射黑白數位式影印基本張數型）

五、規格需求（請勾選項次）：
□ 第1項：15~24張/分鐘
□ 第2項：25~34張/分鐘
□ 第3項：35~44張/分鐘
□ 第4項：45~54張/分鐘
□ 第5項：55~64張/分鐘
□ 第6項：65張以上/分鐘

六、⚠️ 重要注意事項：
(一) 每筆訂單「單一規格項目」訂購數量不得超過該契約品項之可訂購數量。
(二) 如交貨機型具傳真功能，應一併檢附NCC「電信終端設備審定證明」或「型式認證證明」影本。

七、其他條件：
(一) 本案採共同供應契約採購，請至政府電子採購網查詢適用廠商。
(二) 下訂前請先洽立約商確認產品是否取得環保標章或節能標章。
(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "🖨️ 共契：二手影印機租賃-雷射彩色 (第2組)": {
            "category": "資訊設備類",
            "budget_hint": 80000,
            "required_documents": ["出廠證明", "保固書"],
            "content": """一、品項名稱：二手影印機租賃（雷射彩色數位式）
二、數量：___台
三、租賃期間：___個月
四、共同供應契約資訊：
    契約編號：LP5-114035
    契約期間：114年12月05日起至115年11月30日止
    組別：第2組（雷射彩色數位式影印基本張數型）

五、規格需求（請勾選項次）：
□ 第1項：20~29張/分鐘
□ 第2項：30~39張/分鐘
□ 第3項：40~49張/分鐘
□ 第4項：50張以上/分鐘

六、預估影印數量（必填）：
□ 第7項：預估黑白影印數量___張
□ 第8項：預估彩色影印數量___張
※ 訂購時須一併下訂租賃期間預估影印數量

七、⚠️ 重要注意事項：
(一) 訂購第2組時【必須】一併下訂第7-8項（預估影印數量）。
(二) 依契約第六、(三)條規定，於最後1次驗收付款時，須於驗收紀錄內記載全案付款金額及列印張數。
(三) 每筆訂單「單一規格項目」訂購數量不得超過該契約品項之可訂購數量。
(四) 如交貨機型具傳真功能，應一併檢附NCC「電信終端設備審定證明」影本。

八、其他條件：
(一) 本案採共同供應契約採購，請至政府電子採購網查詢適用廠商。
(二) 下訂前請先洽立約商確認產品是否取得環保標章或節能標章。
(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "🖨️ 共契：二手影印機租賃-噴墨彩色 (第3組)": {
            "category": "資訊設備類",
            "budget_hint": 60000,
            "required_documents": ["出廠證明", "保固書"],
            "content": """一、品項名稱：二手影印機租賃（噴墨彩色數位式）
二、數量：___台
三、租賃期間：___個月
四、共同供應契約資訊：
    契約編號：LP5-114035
    契約期間：114年12月05日起至115年11月30日止
    組別：第3組（噴墨彩色數位式影印基本張數型）

五、規格需求（請勾選項次）：
□ 第1項：20~29張/分鐘
□ 第2項：30張以上/分鐘

六、預估影印數量（必填）：
□ 第9項：預估黑白影印數量___張
□ 第10項：預估彩色影印數量___張
※ 訂購時須一併下訂租賃期間預估影印數量

七、⚠️ 重要注意事項：
(一) 訂購第3組時【必須】一併下訂第9-10項（預估影印數量）。
(二) 依契約第六、(三)條規定，於最後1次驗收付款時，須於驗收紀錄內記載全案付款金額及列印張數。
(三) 每筆訂單「單一規格項目」訂購數量不得超過該契約品項之可訂購數量。
(四) 如交貨機型具傳真功能，應一併檢附NCC「電信終端設備審定證明」影本。

八、其他條件：
(一) 本案採共同供應契約採購，請至政府電子採購網查詢適用廠商。
(二) 下訂前請先洽立約商確認產品是否取得環保標章或節能標章。
(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        # ============ 共同供應契約範本 (LP5-114036) ============
        "🖨️ 共契：雷射黑白多功能複合機 (第1組)": {
            "category": "資訊設備類",
            "budget_hint": 80000,
            "required_documents": ["出廠證明", "原廠保證書", "保固書", "使用手冊"],
            "content": """一、品項名稱：雷射黑白數位式多功能複合機
二、數量：___台
三、共同供應契約資訊：
    契約編號：LP5-114036
    契約期間：114年12月04日起至115年11月30日止
    組別：第1組（雷射黑白數位式多功能複合機）

四、規格需求（請勾選項次）：
□ 第1項：15~24張/分鐘，一段紙匣，記憶體128MB
□ 第2項：25~34張/分鐘，二段紙匣或1,000張，記憶體512MB，自動雙面
□ 第3項：35~44張/分鐘，二段紙匣或1,000張，記憶體1GB，硬碟80GB
□ 第4項：45~54張/分鐘，三段紙匣或1,500張，記憶體1GB，硬碟80GB
□ 第5項：55~64張/分鐘，四段紙匣或3,000張，記憶體2GB，硬碟80GB
□ 第6項：65張以上/分鐘，四段紙匣或3,000張，記憶體2GB，硬碟80GB

五、基本規格（各項次通用）：
(一) 機體型式：落地型，原稿台固定式
(二) 顯像方式：數位式雷射或LED顯像
(三) 影印解析度：掃瞄/列印 600dpi（含）以上
(四) 影印尺寸：A3~A5
(五) 多張手送：50張（含）以上
(六) 影印倍率：縮放25%~400%（含）以上，微調1%
(七) 面板及操作：按鍵操作模式／液晶顯示面板，中文或英文
(八) 網路連接介面：100BaseTX/10BaseT網路卡
(九) 列印功能：解析度600dpi以上，支援GDI或PCL5或PCL6

六、保固服務：依共同供應契約條款辦理。

七、注意事項：
• 每筆訂單「單一規格項目」訂購數量不得超過該契約品項之可訂購數量。
• 下訂前請先洽立約商確認產品是否取得環保標章或節能標章。

八、其他條件：
(一) 本案採共同供應契約採購，請至政府電子採購網查詢適用廠商。
(二) 附加採購（如有）依《共同供應契約實施辦法》第6條第2項規定辦理。
(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "🖨️ 共契：雷射彩色多功能複合機 (第2組)": {
            "category": "資訊設備類",
            "budget_hint": 150000,
            "required_documents": ["出廠證明", "原廠保證書", "保固書", "使用手冊"],
            "content": """一、品項名稱：雷射彩色數位式多功能複合機
二、數量：___台
三、共同供應契約資訊：
    契約編號：LP5-114036
    契約期間：114年12月04日起至115年11月30日止
    組別：第2組（雷射彩色數位式多功能複合機）

四、規格需求（請勾選項次）：
□ 第1項：黑白/彩色 20~29張/分鐘，二段紙匣或1,000張，記憶體1GB，硬碟160GB
□ 第2項：黑白/彩色 30~39張/分鐘，二段紙匣或1,000張，記憶體1GB，硬碟160GB
□ 第3項：黑白/彩色 40~49張/分鐘，三段紙匣或1,500張，記憶體1GB，硬碟160GB
□ 第4項：黑白/彩色 50張以上/分鐘，三段紙匣或1,500張，記憶體2GB，硬碟160GB

五、基本規格（各項次通用）：
(一) 機體型式：落地型，原稿台固定式
(二) 顯像方式：數位式雷射或LED顯像，黃、紅、青、黑四色碳粉
(三) 影印解析度：掃瞄/列印 600dpi（含）以上
(四) 影印尺寸：A3~A5
(五) 送紙系統：多張手送50張（含）以上
(六) 影印倍率：縮放25%~400%（含）以上，微調1%
(七) 自動送稿裝置：自動雙面送稿機，原稿容量50張（含）以上
(八) 自動雙面影印：支援
(九) 面板及操作：按鍵操作模式／液晶顯示面板，中文或英文
(十) 網路連接介面：100BaseTX/10BaseT網路卡
(十一) 列印功能：解析度600dpi以上，支援GDI或PCL5或PCL6

六、保固服務：依共同供應契約條款辦理。

七、其他條件：
(一) 本案採共同供應契約採購，請至政府電子採購網查詢適用廠商。
(二) 附加採購（如有）依《共同供應契約實施辦法》第6條第2項規定辦理。
(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "🖨️ 共契：噴墨彩色多功能複合機 (第3組)": {
            "category": "資訊設備類",
            "budget_hint": 120000,
            "required_documents": ["出廠證明", "原廠保證書", "保固書", "使用手冊"],
            "content": """一、品項名稱：噴墨彩色數位式多功能複合機
二、數量：___台
三、共同供應契約資訊：
    契約編號：LP5-114036
    契約期間：114年12月04日起至115年11月30日止
    組別：第3組（噴墨彩色數位式多功能複合機）

四、規格需求（請勾選項次）：
□ 第1項：黑白/彩色 20~29張/分鐘，二段紙匣或1,000張，記憶體2GB RAM
□ 第2項：黑白/彩色 30張以上/分鐘，二段紙匣或1,000張，記憶體2GB RAM

五、基本規格（各項次通用）：
(一) 掃描速度（A4尺寸 200dpi）：黑白單面20ppm以上，黑白雙面40ipm以上
(二) 機體型式：落地型，原稿台固定式
(三) 顯像方式：氣泡式噴墨或微針點式壓電噴墨技術，防水墨水
(四) 影印解析度：掃瞄/列印 600dpi（含）以上
(五) 影印尺寸：A3~A5
(六) 送紙系統：多張手送50張（含）以上
(七) 影印倍率：縮放25%~400%（含）以上，微調1%
(八) 自動送稿裝置：自動雙面送稿機，原稿容量50張（含）以上
(九) 自動雙面影印：支援
(十) 面板及操作：按鍵操作模式／液晶顯示面板，中文或英文
(十一) 網路連接介面：10BaseT/100BaseTX/1000BaseT網路卡，支援IPV6
(十二) 列印功能：解析度1200dpi以上，支援ESC/P-R或PCL5或PCL6及PS3

六、保固服務：依共同供應契約條款辦理。

七、其他條件：
(一) 本案採共同供應契約採購，請至政府電子採購網查詢適用廠商。
(二) 附加採購（如有）依《共同供應契約實施辦法》第6條第2項規定辦理。
(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "📠 共契：傳真機/多功能事務機 (第4組)": {
            "category": "資訊設備類",
            "budget_hint": 30000,
            "required_documents": ["出廠證明", "原廠保證書", "保固書", "使用手冊"],
            "content": """一、品項名稱：傳真機/多功能事務機
二、數量：___台
三、共同供應契約資訊：
    契約編號：LP5-114036
    契約期間：114年12月04日起至115年11月30日止
    組別：第4組（傳真機）

四、規格需求（請勾選項次）：
□ 第1項：A4網路型（PC-FAX+自動雙面送稿及雙面高速列印），30ppm
□ 第2項：A4網路型平台式多功能事務機（PC-FAX+網路列印），25ppm
□ 第3項：A4網路型平台式多功能事務機（PC-FAX+雙面高速列印），31ppm
□ 第4項：A4網路型平台式多功能事務機（PC-FAX+自動雙面送稿及雙面高速列印），40ppm
□ 第5項：A4網路型平台式彩色多功能事務機（PC-FAX），黑白/彩色16ppm
□ 第6項：A4網路型平台式彩色多功能事務機（PC-FAX+雙面高速列印），黑白/彩色21ppm

五、基本規格（各項次通用）：
(一) 機體型式：桌上型，收送兼用
(二) 記錄方式：雷射碳粉式或數位光電式記錄（普通紙傳真機）
(三) 記錄紙尺寸：A4（含）以上
(四) 壓縮方式：MH、MR、MMR
(五) 傳送速度：3~4秒/張（含）以內
(六) 掃瞄密度：水平8L/mm，垂直3.85L/7.7L/15.4L/mm
(七) 斷電保護功能：資料保存1小時（含）以上
(八) 影印功能：連續1~99張，倍率25%~400%
(九) 記憶短縮撥號：100組（含）以上
(十) 傳送速率：33.6k bps（含）以上
(十一) 具免持聽筒撥號、平台式掃描及傳真功能
(十二) 支援作業系統：Win10（含）以上
(十三) 網路功能：內建10/100 Base-Tx網路功能

六、保固服務：依共同供應契約條款辦理。

七、其他條件：
(一) 本案採共同供應契約採購，請至政府電子採購網查詢適用廠商。
(二) 附加採購（如有）依《共同供應契約實施辦法》第6條第2項規定辦理。
(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        # ============ 共同供應契約範本 (LP5-114025 投影機設備) ============
        "📽️ 共契：單槍投影機 (第1組)": {
            "category": "資訊設備類",
            "budget_hint": 50000,
            "required_documents": ["出廠證明", "原廠保證書", "保固書", "使用手冊"],
            "content": """一、品項名稱：單槍投影機
二、數量：___台
三、共同供應契約資訊：
    契約編號：LP5-114025
    契約期間：114年11月01日起至115年10月31日止
    組別：第1組（單槍投影機）

四、規格需求（請勾選項次）：
□ 第1項：4000~4500流明，XGA解析度
□ 第2項：4500~5000流明，XGA解析度
□ 第3項：5000~6000流明，XGA解析度
□ 第4項：6000流明以上，XGA解析度
□ 第5項：4000流明以上，WXGA解析度（白色/彩色亮度）
□ 第6項：4000~4500流明，Full HD解析度（白色/彩色亮度）
□ 第7項：4500~5500流明，Full HD解析度（白色/彩色亮度）
□ 第8項：5500流明以上，Full HD解析度（白色/彩色亮度）
□ 第9項：5500流明以上，WXGA解析度（白色/彩色亮度）

五、基本規格（各項次通用）：
(一) 型式：三片TFT LCD或單片DMD DLP或D-ILA裝置
(二) 電源規格：AC 110V~120V/AC 200V~240V
(三) 投影尺寸：最大300吋（含）以上
(四) 投影方式：前投、後投、懸掛皆可適用
(五) 輸入訊號：HDMI端子一組（含）以上
(六) 無線遙控器：隨機附贈
(七) 安全裝置：過熱自動斷電保護裝置
(八) 鏡頭具備ZOOM及FOCUS調整功能
(九) 內建梯形修正功能

六、保固服務：依共同供應契約條款辦理。

七、其他條件：
(一) 本案採共同供應契約採購，請至政府電子採購網查詢適用廠商。
(二) 附加採購（如有）依《共同供應契約實施辦法》第6條第2項規定辦理。
(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "📽️ 共契：短焦及互動投影機 (第3組)": {
            "category": "資訊設備類",
            "budget_hint": 80000,
            "required_documents": ["出廠證明", "原廠保證書", "保固書", "使用手冊"],
            "content": """一、品項名稱：短焦及互動投影機
二、數量：___台
三、共同供應契約資訊：
    契約編號：LP5-114025
    契約期間：114年11月01日起至115年10月31日止
    組別：第3組（短焦及互動投影機）

四、規格需求（請勾選項次）：
□ 第1項：3000流明，XGA，投射比0.64:1以下
□ 第2項：3000流明，WXGA，投射比0.64:1以下
□ 第3項：3500流明，XGA，投射比0.64:1以下
□ 第4項：3500流明，Full HD，投射比0.64:1以下
□ 第5項：3000流明以上（白色/彩色），WXGA，投射比0.46:1以下
□ 第6項：3500流明以上（白色/彩色），Full HD，投射比0.3:1以下
□ 第7項：3500流明以上（白色/彩色），Full HD，投射比0.64:1以下，【互動功能】

五、基本規格（各項次通用）：
(一) 型式：三片TFT LCD或單片DMD DLP或D-ILA裝置
(二) 電源規格：AC 110V~120V/AC 200V~240V
(三) 投影方式：懸掛
(四) 輸入訊號：HDMI端子一組（含）以上
(五) 無線遙控器：隨機附贈
(六) 安全裝置：過熱自動斷電保護裝置
(七) 鏡頭具備FOCUS調整功能
(八) 內建梯形修正功能

六、互動功能（第7項適用）：
(一) 具原廠標準設計之內建書寫功能（含書寫筆）
(二) 可於投影畫面上直接書寫及操作電腦
(三) 隨機軟體具備：書寫及板擦、控制電腦、記錄及儲存功能
(四) 支援繁體中文介面及Windows 11（含）以上

七、保固服務：依共同供應契約條款辦理。

八、其他條件：
(一) 本案採共同供應契約採購，請至政府電子採購網查詢適用廠商。
(二) 互動投影機應為原廠標準設計之整體產品，不接受組合產品。
(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "📽️ 共契：無線網路固態光源投影機 (第4組)": {
            "category": "資訊設備類",
            "budget_hint": 100000,
            "required_documents": ["出廠證明", "原廠保證書", "保固書", "使用手冊"],
            "content": """一、品項名稱：無線網路固態光源投影機
二、數量：___台
三、共同供應契約資訊：
    契約編號：LP5-114025
    契約期間：114年11月01日起至115年10月31日止
    組別：第4組（無線網路固態光源投影機）

四、規格需求（請勾選項次）：
□ 第1項：5000~6000流明，WXGA，投射比0.64:1以下
□ 第2項：6000流明以上，WUXGA，投射比0.64:1以下
□ 第3項：4000流明以上（白色/彩色），Full HD，300吋
□ 第4項：4000流明以上（白色/彩色），WUXGA，300吋

五、基本規格（各項次通用）：
(一) 型式：三片TFT LCD或單片DMD DLP或D-ILA裝置
(二) 電源規格：AC 110V~120V/AC 200V~240V
(三) 輸出光源：雷射光源或LED光源或雷射與LED混合光源
(四) 具原廠標準設計之無線電腦資料傳輸功能（含無線網卡或無線網路裝置）
(五) 輸入訊號：HDMI端子一組（含）以上
(六) 無線遙控器：隨機附贈
(七) 安全裝置：過熱自動斷電保護裝置
(八) 內建梯形修正功能

六、保固服務：依共同供應契約條款辦理。

七、其他條件：
(一) 本案採共同供應契約採購，請至政府電子採購網查詢適用廠商。
(二) 附加採購（如有）依《共同供應契約實施辦法》第6條第2項規定辦理。
(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "🖥️ 共契：投影銀幕 (第5組)": {
            "category": "資訊設備類",
            "budget_hint": 15000,
            "required_documents": ["出廠證明", "原廠保證書", "保固書"],
            "content": """一、品項名稱：投影銀幕（電動式）
二、數量：___組
三、共同供應契約資訊：
    契約編號：LP5-114025
    契約期間：114年11月01日起至115年10月31日止
    組別：第5組（投影銀幕）

四、規格需求（請勾選項次）：
□ 第1項：70"×70"，軸心式管狀馬達
□ 第2項：70"×70"，側掛同步馬達
□ 第3項：84"×84"，軸心式管狀馬達
□ 第4項：84"×84"，側掛同步馬達
□ 第5項：6'×8'，軸心式管狀馬達
□ 第6項：6'×8'，側掛同步馬達
□ 第7項：8'×10'，軸心式管狀馬達
□ 第8項：8'×10'，側掛同步馬達

五、布幕選擇（下訂時指定）：
□ 珠光布幕（增益值2.4以上，視角上下各30°以上）
□ 蓆白布幕（增益值1以上，視角上下各50°以上）

六、基本規格（各項次通用）：
(一) 型式：電動式
(二) 布幕材質：珠光或蓆白，完全無接縫，玻璃纖維或膠合纖維底幕，具防霉及防火阻燃功能
(三) 外殼：防銹蝕金屬或合金鋼板，附兩端側蓋
(四) 馬達：符合CE或UL認證，銀幕捲軸具防震及防噪音裝置
(五) 電源規格：AC 110V~120V/AC 200V~240V
(六) 布幕控制：「上、下、停」三段式控制開關，附無線遙控器，具昇降自動停止裝置
(七) 具布幕整平輔助裝置

七、保固服務：依共同供應契約條款辦理。

八、其他條件：
(一) 本案採共同供應契約採購，請至政府電子採購網查詢適用廠商。
(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "📽️ 共契：DLP固態光源投影機 (第6組)": {
            "category": "資訊設備類",
            "budget_hint": 80000,
            "required_documents": ["出廠證明", "原廠保證書", "保固書", "使用手冊"],
            "content": """一、品項名稱：DLP固態光源投影機
二、數量：___台
三、共同供應契約資訊：
    契約編號：LP5-114025
    契約期間：114年11月01日起至115年10月31日止
    組別：第6組（DLP固態光源投影機）

四、規格需求（請勾選項次）：
□ 第1項：3500~4000流明，XGA，投射比0.64:1以下
□ 第2項：5000流明以上，XGA，投射比0.64:1以下
□ 第3項：4000~5000流明，WXGA，投射比0.64:1以下
□ 第4項：5000~6000流明，WXGA
□ 第5項：6000流明以上，WXGA
□ 第6項：4000~5000流明，Full HD
□ 第7項：5000~6000流明，Full HD
□ 第9項：6000流明以上，Full HD
□ 第11項：4000流明以上，WUXGA，投射比0.3:1以下
□ 第12項：5000流明以上，WUXGA，投射比0.3:1以下

五、基本規格（各項次通用）：
(一) 型式：單片DMD DLP或D-ILA裝置
(二) 電源規格：AC 110V~120V/AC 200V~240V
(三) 輸出光源：雷射光源或LED光源或雷射與LED混合光源
(四) 投影尺寸：最大300吋（含）以上
(五) 投影方式：前投、後投、懸掛皆可適用
(六) 輸入訊號：HDMI端子一組（含）以上
(七) 無線遙控器：隨機附贈
(八) 安全裝置：過熱自動斷電保護裝置
(九) 鏡頭具備ZOOM及FOCUS調整功能
(十) 內建梯形修正功能

六、保固服務：依共同供應契約條款辦理。

七、其他條件：
(一) 本案採共同供應契約採購，請至政府電子採購網查詢適用廠商。
(二) 附加採購（如有）依《共同供應契約實施辦法》第6條第2項規定辦理。
(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "📽️ 共契：3LCD固態光源投影機 (第7組)": {
            "category": "資訊設備類",
            "budget_hint": 90000,
            "required_documents": ["出廠證明", "原廠保證書", "保固書", "使用手冊"],
            "content": """一、品項名稱：3LCD固態光源投影機
二、數量：___台
三、共同供應契約資訊：
    契約編號：LP5-114025
    契約期間：114年11月01日起至115年10月31日止
    組別：第7組（3LCD固態光源投影機）

四、規格需求（請勾選項次）：
□ 第1項：4000~5000流明（白色/彩色），XGA
□ 第2項：5000~6000流明（白色/彩色），XGA
□ 第3項：6000流明以上（白色/彩色），XGA
□ 第4項：4000~5000流明（白色/彩色），WXGA
□ 第5項：5000~6000流明（白色/彩色），WXGA
□ 第6項：6000流明以上（白色/彩色），WXGA
□ 第7項：5000~6000流明（白色/彩色），WUXGA
□ 第8項：6000~7000流明（白色/彩色），WUXGA
□ 第9項：7000~8000流明（白色/彩色），WUXGA
□ 第10項：8000~10000流明（白色/彩色），WUXGA
□ 第11項：10000流明以上（白色/彩色），WUXGA
□ 第12項：3500~5000流明（白色/彩色），WXGA，投射比0.64:1以下
□ 第13項：5000流明以上（白色/彩色），WUXGA，投射比0.64:1以下
□ 第15項：3500流明以上（白色/彩色），Full HD，【互動功能】

五、基本規格（各項次通用）：
(一) 型式：三片TFT LCD裝置
(二) 電源規格：AC 110V~120V/AC 200V~240V
(三) 輸出光源：雷射光源或LED光源或雷射與LED混合光源
(四) 投影尺寸：最大300吋（含）以上
(五) 投影方式：前投、後投、懸掛皆可適用
(六) 輸入訊號：HDMI端子一組（含）以上
(七) 無線遙控器：隨機附贈
(八) 安全裝置：過熱自動斷電保護裝置
(九) 鏡頭具備ZOOM及FOCUS調整功能
(十) 內建梯形修正功能

六、互動功能（第15項適用）：
(一) 具原廠標準設計之內建書寫功能（含書寫筆）
(二) 隨機軟體具備：書寫及板擦、控制電腦、記錄及儲存功能
(三) 支援繁體中文介面及Windows 11（含）以上

七、保固服務：依共同供應契約條款辦理。

八、其他條件：
(一) 本案採共同供應契約採購，請至政府電子採購網查詢適用廠商。
(二) 互動投影機應為原廠標準設計之整體產品，不接受組合產品。
(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        # ============ 共同供應契約範本 (LP5-114031 印刷機耗材) ============
        "🖨️ 共契：印刷機油墨-RISO (第1組)": {
            "category": "資訊設備類",
            "budget_hint": 20000,
            "required_documents": ["出廠證明"],
            "content": """一、品項名稱：印刷機用油墨
二、數量：___瓶
三、共同供應契約資訊：
    契約編號：LP5-114031
    契約期間：114年11月01日起至115年10月31日止
    組別：第1組（RISO廠牌）

四、規格需求（請勾選項次）：
□ 第1項：油墨 1000ml，適用SF系列/SD系列，單筆訂購1-10瓶
□ 第2項：油墨 1000ml，適用RZ-970A/RZ-1070A/MZ-970系列，單筆訂購1-50瓶
□ 第3項：油墨 1000ml，適用RZ-970A/RZ-1070A/MZ-970系列，單筆訂購51-100瓶
□ 第4項：版紙 100m以上，適用SF B4系列/SD B4系列，單筆訂購1-30捲
□ 第5項：版紙 100m以上，適用SF A3系列/SD A3系列，單筆訂購1-30捲
□ 第6項：版紙 100m以上，適用RZ B4系列，單筆訂購1-50捲
□ 第7項：版紙 103m以上，適用RZ A3系列/MZ770，單筆訂購1-30捲

五、適用機型對照：
• SF系列：5230AN、5330AN、5350A
• SD系列：5430、5360、5380
• RZ系列：RZ-970A、RZ-1070A
• MZ系列：MZ-970、MZ770

六、⚠️ 重要注意事項：
(一) 每次訂購金額至少達新臺幣5,000元為原則。
(二) 訂購金額低於5,000元者，立約商得不接受訂購或運送費用由訂購機關核實支付。
(三) 如與立約商另有議定交貨期限者，從其約定。
(四) 每筆訂單「單一規格項目」訂購數量不得超過該契約品項之可訂購數量。

七、其他條件：
(一) 本案採共同供應契約採購，請至政府電子採購網查詢適用廠商。
(二) 請確認現有印刷機機型後再選擇適用項次。
(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "🖨️ 共契：印刷機油墨-Gestetner/RICOH (第2組)": {
            "category": "資訊設備類",
            "budget_hint": 15000,
            "required_documents": ["出廠證明"],
            "content": """一、品項名稱：印刷機用油墨/版紙
二、數量：___瓶/捲
三、共同供應契約資訊：
    契約編號：LP5-114031
    契約期間：114年11月01日起至115年10月31日止
    組別：第2組（Gestetner/RICOH廠牌）

四、規格需求（請勾選項次）：
□ 第1項：油墨 600ml，適用5308b/5308b+/5430/DX3440/JP1250/JP1235/JP3000，單筆訂購1-10瓶
□ 第2項：油墨 600ml，適用6244/DX4542/JP4500，單筆訂購1-10瓶
□ 第3項：版紙 125m以上，適用6244/DX4542/JP4500，單筆訂購1-10捲

五、適用機型對照：
• CPI 7：5308b、5308b+、5430、DX3440
• CPI 11：6244、DX4542
• CPMT 23：6244、DX4542
• JP系列：JP1250、JP1235、JP3000、JP4500

六、⚠️ 重要注意事項：
(一) 每次訂購金額至少達新臺幣5,000元為原則。
(二) 訂購金額低於5,000元者，立約商得不接受訂購或運送費用由訂購機關核實支付。
(三) 如與立約商另有議定交貨期限者，從其約定。
(四) 每筆訂單「單一規格項目」訂購數量不得超過該契約品項之可訂購數量。

七、其他條件：
(一) 本案採共同供應契約採購，請至政府電子採購網查詢適用廠商。
(二) 請確認現有印刷機機型後再選擇適用項次。
(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        # ============ 共同供應契約範本 (LP5-113051 數位式印刷機設備) ============
        "🖨️ 共契：數位式印刷機設備 (第1組)": {
            "category": "資訊設備類",
            "budget_hint": 200000,
            "required_documents": ["出廠證明", "原廠保證書", "保固書", "使用手冊"],
            "content": """一、品項名稱：數位式印刷機設備
二、數量：___台
三、共同供應契約資訊：
    契約編號：LP5-113051
    契約期間：114年03月01日起至115年2月28日止
    組別：第1組（數位式印刷機設備）

四、規格需求（請勾選項次）：
□ 第1項：B4以上，300×300dpi，60~120ppm，單色油墨
□ 第2項：A3以上，300×400dpi，60~120ppm，單色油墨
□ 第3項：A3以上，600×600dpi，60~130ppm，單色油墨
□ 第4項：A3以上，600×600dpi，60~150ppm，雙色（紅、黑）油墨

五、基本規格（各項次通用）：
(一) 機體型式：桌上型，掀蓋式
(二) 印刷方式：普通紙，油墨印刷
(三) 製版方式：數位式版紙製版
(四) 影印倍率：固定倍率縮小/放大，微調倍率1%，任意倍率50~200%
(五) 面板及操作：按鍵或液晶，中文或英文標示

六、保固服務：依共同供應契約條款辦理。

七、其他條件：
(一) 本案採共同供應契約採購，請至政府電子採購網查詢適用廠商。
(二) 其他配備以市售原廠型錄為準。
(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "🖨️ 共契：數位式無版印刷機設備 (第2組)": {
            "category": "資訊設備類",
            "budget_hint": 500000,
            "required_documents": ["出廠證明", "原廠保證書", "保固書", "使用手冊"],
            "content": """一、品項名稱：數位式無版印刷機設備
二、數量：___台
三、共同供應契約資訊：
    契約編號：LP5-113051
    契約期間：114年03月01日起至115年2月28日止
    組別：第2組（數位式無版印刷機設備）

四、規格需求（請勾選項次）：
□ 第1項：A5~A3，600×600dpi，120ppm，單色油墨或水墨
□ 第2項：A5~A3，600×600dpi，120ppm，雙色（紅、黑）油墨或水墨
□ 第3項：A5~A3，600×600dpi，120ppm，四色（含）以上油墨或水墨

五、基本規格（各項次通用）：
(一) 機體型式：桌上型或落地型
(二) 印刷尺寸：A5~A3（含）以上
(三) 用紙厚度：60~150g/m²（含）以上
(四) 送紙系統：前置式紙匣二段（含）容量500張以上，多張手送1000張（含）以上
(五) 電子分頁、自動雙面印刷
(六) 面板及操作：液晶顯示或按鍵，中文或英文標示
(七) 記憶體：1GB（含）以上
(八) 硬碟容量：300GB（含）以上
(九) 網路介面：10Base-T/100BaseTX/1000Base-T
(十) 網路協定：TCP/IP
(十一) 驅動程式：支援Windows 10（含）以上
(十二) 電腦連線功能：單機及網路連線列印

六、保固服務：依共同供應契約條款辦理。

七、其他條件：
(一) 本案採共同供應契約採購，請至政府電子採購網查詢適用廠商。
(二) 其他配備以市售原廠型錄為準。
(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        # ============ 共同供應契約範本 (LP5-114008 傳真機及影印機耗材) ============
        "🖨️ 共契：傳真機及影印機耗材-Brother (第1組)": {
            "category": "資訊設備類",
            "budget_hint": 10000,
            "required_documents": [],
            "content": """一、品項名稱：傳真機及影印機耗材（Brother）
二、數量：___組/個
三、共同供應契約資訊：
    契約編號：LP5-114008
    契約期間：114年07月01日起至115年06月30日止
    組別：第1組（Brother）

四、常用耗材項次（請依機型選擇）：
□ TN-2360：標準容量碳粉，適用HL-L2320D/L2365DW/DCP-2540DW/MFC-L2700系列，1,200張
□ TN-2484：高容量碳粉，適用HL-L2375DW/MFC-L2770DW，4,500張
□ DR-2455：感光滾筒組，適用HL-L2375DW/MFC-L2715DW/MFC-L2770DW，12,000張
□ DR-420：感光滾筒組，適用DCP-7060D/HL-2220/2240系列/MFC-7360系列，12,000張
□ TN-263BK/C/M/Y：標準容量彩色碳粉匣，適用HL-L3270CDW/MFC-L3750CDW

五、訂購數量限制：
• 碳粉：單筆訂購限1~30組
• 感光滾筒：單筆訂購限1~10組

六、⚠️ 重要注意事項：
(一) 本案係依政府採購法第22條第1項第4款以【限制性招標】方式辦理。
(二) 採購前請先依採購法施行細則第23條之1規定，簽報機關首長核准。
(三) 每次訂購金額至少達新臺幣5,000元（隨機器訂購者不在此限）。
(四) 訂購金額低於5,000元者，運送費用由訂購機關核實支付，立約商得不接受訂購。
(五) 每筆訂單「單一規格項目」訂購數量不得超過該契約品項之可訂購數量。

七、其他條件：
(一) 本案採共同供應契約採購，請至政府電子採購網查詢適用廠商及完整品項。
(二) 請確認現有設備機型後再選擇適用耗材。
(三) 全區得標廠商家數上限：6家
(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "🖨️ 共契：傳真機及影印機耗材-Canon (第2組)": {
            "category": "資訊設備類",
            "budget_hint": 15000,
            "required_documents": [],
            "content": """一、品項名稱：傳真機及影印機耗材（Canon）
二、數量：___支/組/個
三、共同供應契約資訊：
    契約編號：LP5-114008
    契約期間：114年07月01日起至115年06月30日止
    組別：第2組（Canon）

四、常用耗材系列（請依機型選擇）：
【黑白影印機耗材】
□ NPG-59：碳粉/滾筒，適用iR2002N/2004N/2006N
□ NPG-51/50：碳粉，適用iR2520/2525/2535i/2545i
□ NPG-84/87：碳粉/滾筒，適用iRA2625/iR2725/2925
□ NPG-73/86：碳粉/滾筒，適用iRA45xx/47xx/DX48xx/49xx

【彩色影印機耗材】
□ NPG-46：碳粉（黑/青/紅/黃）/滾筒，適用iRA C5030/5035/5235/5240
□ NPG-52：碳粉/滾筒，適用iRA C2020/2030/2220/2225/2230
□ NPG-67/88：碳粉/滾筒，適用iRA C33xx/35xx/37xx/38xx/C39xx
□ NPG-71/83：碳粉/滾筒，適用iRA C55xx/57xx/DX C58xx

【噴墨機耗材】
□ PGI-7700XL/XXL：墨水（黑/藍/紅/黃），適用WG7740/WG7750F

五、訂購數量限制：
• 碳粉：單筆訂購限1~30支
• 滾筒：單筆訂購限1~10組

六、⚠️ 重要注意事項：
(一) 本案係依政府採購法第22條第1項第4款以【限制性招標】方式辦理。
(二) 採購前請先依採購法施行細則第23條之1規定，簽報機關首長核准。
(三) 每次訂購金額至少達新臺幣5,000元（隨機器訂購者不在此限）。

七、其他條件：
(一) 本案採共同供應契約採購，請至政府電子採購網查詢完整品項。
(二) 全區得標廠商家數上限：3家
(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "🖨️ 共契：傳真機及影印機耗材-FUJIFILM (第5組)": {
            "category": "資訊設備類",
            "budget_hint": 15000,
            "required_documents": [],
            "content": """一、品項名稱：傳真機及影印機耗材（FUJIFILM/Xerox）
二、數量：___瓶/組
三、共同供應契約資訊：
    契約編號：LP5-114008
    契約期間：114年07月01日起至115年06月30日止
    組別：第5組（FUJIFILM）

四、常用耗材系列（請依機型選擇）：
【ApeosPort/DocuCentre系列】
□ CT201370~CT201373：碳粉（黑/青/紅/黃），適用AP/DC-IV C2270/3370/4470/5570
□ CT202488~CT202491：碳粉，適用Apeos C2060/2560/3060、DC-V C2263/2265
□ CT202634~CT202637：碳粉，適用AP-VI/VII C系列
□ CT202726：碳粉（黑），適用AP-V 2060/3060/3065、Apeos 2560/3060/3560
□ CT203582~CT203584：碳粉，適用Apeos C3070~C7070

【圓鼓組】
□ CT350851：圓鼓組，適用AP/DC-IV C2270~C5570系列
□ CT351088/CT351356：圓鼓組，適用DC-V C2263/2265、Apeos C2060/2560/3060
□ CT351105：圓鼓組，適用AP-VI/VII C系列
□ CT351312/CT351326：圓鼓組，適用Apeos C3070~C7070、Apeos 4570/5570

五、訂購數量限制：
• 碳粉：單筆訂購限1~30瓶
• 圓鼓組：單筆訂購限1~10組

六、⚠️ 重要注意事項：
(一) 本案係依政府採購法第22條第1項第4款以【限制性招標】方式辦理。
(二) 採購前請先依採購法施行細則第23條之1規定，簽報機關首長核准。
(三) 每次訂購金額至少達新臺幣5,000元（隨機器訂購者不在此限）。

七、其他條件：
(一) 本案採共同供應契約採購，請至政府電子採購網查詢完整品項。
(二) 全區得標廠商家數上限：2家
(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "🖨️ 共契：傳真機及影印機耗材-RICOH (第9組)": {
            "category": "資訊設備類",
            "budget_hint": 12000,
            "required_documents": [],
            "content": """一、品項名稱：傳真機及影印機耗材（RICOH）
二、數量：___個
三、共同供應契約資訊：
    契約編號：LP5-114008
    契約期間：114年07月01日起至115年06月30日止
    組別：第9組（RICOH）

四、常用耗材系列（請依機型選擇）：
【黑白機碳粉】
□ 885274：碳粉，適用MP5500~MP9003SP/IM7000，43,000張
□ 885450：碳粉，適用MP2352SP~MP3353SP，11,000張
□ 842010：碳粉，適用MP2001SP/MP2501SP，9,000張
□ 842166/842167：碳粉，適用MP2554SP~MP6055SP/IM2500~IM6000

【彩色機碳粉】
□ 841932~841935：碳粉（黑/青/紅/黃），適用MPC2003SP~MPC2504EXSP
□ 841829~841832：碳粉，適用MPC3003SP~MPC3504EXSP
□ 841865~841868：碳粉，適用MPC4503SP~MPC6004EXSP
□ 842259~842262/842287~842290：碳粉，適用IMC3000~IMC6000
□ 842569~842576：碳粉，適用IMC2010/IMC2510
□ 842510~842513/842534~842537：碳粉，適用IMC3010~IMC6010

【感光滾筒】
□ D8692225：滾筒，適用MP2554SP~MP6055SP，160,000張
□ D1882235/D2442250：滾筒，適用MPC2003SP~MPC2504EXSP
□ D0BK2240/D0BN2240：滾筒顯像組，適用IMC2000~IMC6000

五、訂購數量限制：
• 碳粉：單筆訂購限1~30個
• 感光滾筒：單筆訂購限1~10個

六、⚠️ 重要注意事項：
(一) 本案係依政府採購法第22條第1項第4款以【限制性招標】方式辦理。
(二) 採購前請先依採購法施行細則第23條之1規定，簽報機關首長核准。
(三) 每次訂購金額至少達新臺幣5,000元（隨機器訂購者不在此限）。

七、其他條件：
(一) 本案採共同供應契約採購，請至政府電子採購網查詢完整品項。
(二) 全區得標廠商家數上限：4家
(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "🖨️ 共契：傳真機及影印機耗材-SHARP (第10組)": {
            "category": "資訊設備類",
            "budget_hint": 12000,
            "required_documents": [],
            "content": """一、品項名稱：傳真機及影印機耗材（SHARP）
二、數量：___盒/組
三、共同供應契約資訊：
    契約編號：LP5-114008
    契約期間：114年07月01日起至115年06月30日止
    組別：第10組（SHARP）

四、常用耗材系列（請依機型選擇）：
【彩色機碳粉】
□ MX-23FT-BA/CA/MA/YA：碳粉（黑/青/紅/黃），適用MX-2010U/2310U/3111U/2614N/3114N/2314N
□ MX-61FT-BA/CA/MA/YA：碳粉，適用MX-3050V~6070V/2651~6071系列
□ BP-FT70BA/CA/MA/YA：碳粉，適用BP-50C26~70C65系列

【黑白機碳粉】
□ MX-237FT：碳粉（黑），適用AR-6020/6023D，23,000張
□ MX-315FT：碳粉（黑），適用MX-M266N/M316N/M356N，27,500張
□ MX-561FT：碳粉（黑），適用MX-M465N~M6071T系列，40,000張
□ MX-754FT：碳粉（黑），適用MX-M654N~M7570T系列，83,000張
□ BP-FT300：碳粉（黑），適用BP-30M28~30M35系列，27,500張
□ BP-FT700：碳粉（黑），適用BP-50M31~70M65系列，40,000張

【感光滾筒】
□ MX-312FR：滾筒，適用MX-M266N/M316N/M356N/BP-30M系列，100,000張
□ MX-560DR：滾筒，適用MX-M465N~M6071T系列，300,000張
□ MX36FU-SA/MX36FR-SA：滾筒組/滾筒，適用MX-2010U~3114N系列
□ BP-DR700/BP-DU700：滾筒/滾筒組，適用BP-50M31~70M65系列

五、訂購數量限制：
• 碳粉：單筆訂購限1~30盒
• 感光滾筒：單筆訂購限1~10盒/組

六、⚠️ 重要注意事項：
(一) 本案係依政府採購法第22條第1項第4款以【限制性招標】方式辦理。
(二) 採購前請先依採購法施行細則第23條之1規定，簽報機關首長核准。
(三) 每次訂購金額至少達新臺幣5,000元（隨機器訂購者不在此限）。

七、其他條件：
(一) 本案採共同供應契約採購，請至政府電子採購網查詢完整品項。
(二) 全區得標廠商家數上限：2家
(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        # ============ 共同供應契約範本 (LP5-114004 印刷機原廠油墨、版紙及零配件) ============
        "🖨️ 共契：印刷機耗材-Duplo (第1組)": {
            "category": "資訊設備類",
            "budget_hint": 15000,
            "required_documents": [],
            "content": """一、品項名稱：印刷機原廠油墨、版紙（Duplo）
二、數量：___袋/卷
三、共同供應契約資訊：
    契約編號：LP5-114004
    契約期間：114年07月01日起至115年06月30日止
    組別：第1組（Duplo）

四、耗材項次（請依機型選擇）：
【油墨】
□ DU14L：原廠油墨 1000CC/袋，適用DP-S/DP-U系列（訂購1-20袋/21-60袋）
□ DU04LH：原廠高濃度油墨 1000CC/袋，適用DP-S/DP-U系列（訂購1-20袋）
□ X04：原廠油墨 1000CC/袋，適用DP-X系列（訂購1-20袋/21-60袋）

【版紙】
□ DRU65：版紙 220張/卷，適用DP-U(A3)/DP-S(A3)（訂購1-20卷）
□ DRU55：版紙 220張/卷，適用DP-U(A3)/DP-S(A3)（訂購1-20卷）
□ DRU52：版紙 220張/卷，適用DP-U(B4)/DP-S(B4)（訂購1-20卷）
□ DRX20：版紙 250張/卷，適用DP-X(B4)系列（訂購1-20卷）
□ DRX50：版紙 220張/卷，適用DP-X(A3)系列（訂購1-20卷）
□ DRX80：版紙 220張/卷，適用DP-X850(A3)系列（訂購1-20卷）

五、原產地：日本

六、⚠️ 重要注意事項：
(一) 本案係依政府採購法第22條第1項第4款以【限制性招標】方式辦理。
(二) 採購前請先依採購法施行細則第23條之1第1項規定，簽報機關首長核准。
(三) 每次訂購金額至少達新臺幣5,000元（隨機器訂購者不在此限）。

七、其他條件：
(一) 本案採共同供應契約採購，請至政府電子採購網查詢適用廠商。
(二) 全區得標廠商家數上限：14家
(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "🖨️ 共契：印刷機耗材-RISO (第2組)": {
            "category": "資訊設備類",
            "budget_hint": 20000,
            "required_documents": [],
            "content": """一、品項名稱：印刷機原廠油墨、版紙及零配件（RISO）
二、數量：___瓶/支/組
三、共同供應契約資訊：
    契約編號：LP5-114004
    契約期間：114年07月01日起至115年06月30日止
    組別：第2組（RISO）

四、耗材項次（請依機型選擇）：
【傳統印刷機油墨】
□ S-8113UA：油墨 1000CC，適用RZ/EZ/MZ/SF系列（訂購1-20/21-60/61-100瓶）
□ S-8134UA：高濃度油墨 1000CC，適用RZ970A/RZ1070A/MZ970A/SE/ME/MF/MH系列（訂購1-20/21-60瓶）

【無版印刷機油墨 Comcolor系列】
□ S-6300G~S-6303G：油墨（黑/藍/紅/黃），適用Comcolor 3010/7050/9050系列
□ S-6701G~S-6704G：油墨，適用Comcolor 7150/2150系列
□ S-7250UA~S-7254UA：油墨，適用Comcolor FW1230/2230/5230系列
□ S-8929UA~S-8933UA：油墨，適用Comcolor FT1430/FT2430/FT5230

【版紙】
□ S-8133UA：版紙 250張/支，適用RZ B4/EZ B4/SF5230AN系列（訂購1-20/21-60支）
□ S-8131UA：版紙 220張/支，適用RZ A3/EZ A3/MZ770/SF5330AN/SF5350A系列（訂購1-20/21-60支）
□ S-8140UA：高解析度版紙 220張/支，適用RZ970A/RZ1070A/MZ970A/ME/SE/MF/MH系列
□ S-8130UA：高解析度版紙 220張/支，適用SF5330AN/SF5350A/SF9350A

【滾筒及零配件】（須由技術人員安裝）
□ S-8187W：滾筒，適用SF5230AN系列
□ S-8196EA：滾筒，適用SF5330AN/SF5350A/SF9350A系列
□ S-8268EA：滾筒，適用MF9350A/MH9350A
□ HS7000：CCD掃描組，適用Comcolor FW/FT系列
□ S-5385G：左側分頁裝釘組件，適用Comcolor FW/FT系列

五、原產地：日本/泰國

六、⚠️ 重要注意事項：
(一) 本案係依政府採購法第22條第1項第4款以【限制性招標】方式辦理。
(二) 採購前請先依採購法施行細則第23條之1第1項規定，簽報機關首長核准。
(三) 每次訂購金額至少達新臺幣5,000元（隨機器訂購者不在此限）。

七、其他條件：
(一) 本案採共同供應契約採購，請至政府電子採購網查詢完整品項。
(二) 全區得標廠商家數上限：21家
(三) 部分零配件須由技術人員安裝服務。
(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        # ============ 共同供應契約範本 (LP5-114024 回收再利用碳粉匣) ============
        "♻️ 共契：回收碳粉匣-Brother (第1組)": {
            "category": "資訊設備類",
            "budget_hint": 5000,
            "required_documents": ["環保標章證書"],
            "content": """一、品項名稱：回收再利用碳粉匣（Brother）
二、數量：___支
三、共同供應契約資訊：
    契約編號：LP5-114024
    契約期間：114年08月08日起至115年08月07日止
    組別：第1組（Brother）

四、規格需求（請依機型選擇）：
□ 第1項：適用MFC-7360/7360N/7460DN/7860DW/DCP-7060D/HL-2220/2240D/FAX-2840，高印量2,600張

五、訂購數量限制：
• 單筆訂購限1~60支

六、注意事項：
(一) 本品項為【環保標章產品】，符合機關綠色採購規定。
(二) 請確認現有設備機型後再選擇適用耗材。

七、其他條件：
(一) 本案採共同供應契約採購，請至政府電子採購網查詢適用廠商。
(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "♻️ 共契：回收碳粉匣-EPSON (第2組)": {
            "category": "資訊設備類",
            "budget_hint": 8000,
            "required_documents": ["環保標章證書"],
            "content": """一、品項名稱：回收再利用碳粉匣（EPSON）
二、數量：___支
三、共同供應契約資訊：
    契約編號：LP5-114024
    契約期間：114年08月08日起至115年08月07日止
    組別：第2組（EPSON）

四、規格需求（請依機型選擇）：
□ 第1項：適用WorkForce AL-M400DN，23,700張
□ 第2項：適用AL-M220DN/AL-M310DN/AL-M320DN，6,100張

五、訂購數量限制：
• 單筆訂購限1~60支

六、注意事項：
(一) 本品項為【環保標章產品】，符合機關綠色採購規定。
(二) 請確認現有設備機型後再選擇適用耗材。

七、其他條件：
(一) 本案採共同供應契約採購，請至政府電子採購網查詢適用廠商。
(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "♻️ 共契：回收碳粉匣-Fuji Xerox (第3組)": {
            "category": "資訊設備類",
            "budget_hint": 8000,
            "required_documents": ["環保標章證書"],
            "content": """一、品項名稱：回收再利用碳粉匣（Fuji Xerox）
二、數量：___支
三、共同供應契約資訊：
    契約編號：LP5-114024
    契約期間：114年08月08日起至115年08月07日止
    組別：第3組（Fuji Xerox）

四、規格需求（請依機型選擇）：
【黑白機型】
□ 第1項：DocuPrint 2065/3055，10,000張
□ 第6項：DocuPrint P355d/M355df，10,000張
□ 第11項：DocuPrint P225d/P225db/P265dw/M225dw/M225z/M265z，2,600張

【彩色機型 - CM305df/CP305d】
□ 第2項：黑色，3,000張
□ 第3項：藍色，3,000張
□ 第4項：紅色，3,000張
□ 第5項：黃色，3,000張

【彩色機型 - C5005d】
□ 第7項：黑色，26,000張
□ 第8項：藍色，25,000張
□ 第9項：紅色，25,000張
□ 第10項：黃色，25,000張

五、訂購數量限制：
• 單筆訂購限1~60支

六、注意事項：
(一) 本品項為【環保標章產品】，符合機關綠色採購規定。
(二) 請確認現有設備機型後再選擇適用耗材。

七、其他條件：
(一) 本案採共同供應契約採購，請至政府電子採購網查詢適用廠商。
(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "♻️ 共契：回收碳粉匣-HP (第4組)": {
            "category": "資訊設備類",
            "budget_hint": 10000,
            "required_documents": ["環保標章證書"],
            "content": """一、品項名稱：回收再利用碳粉匣（HP）
二、數量：___支
三、共同供應契約資訊：
    契約編號：LP5-114024
    契約期間：114年08月08日起至115年08月07日止
    組別：第4組（HP）

四、規格需求（請依機型選擇，部分項次已廢標）：
【黑白雷射印表機/事務機】
□ 第2項：LaserJet 5200系列，12,000張
□ 第3項：LaserJet P1505/P1505n/M1522MFP/M1120MFP，2,000張
□ 第4項：LaserJet P1005/P1006，1,500張
□ 第5項：LaserJet P2035/n/2055d/dn/x，2,300張
□ 第7項：LaserJet P3015系列，高印量12,500張
□ 第8項：LaserJet P1102w/M1132，1,600張
□ 第14項：LaserJet Pro M401/M425，2,700張
□ 第15項：LaserJet Pro M401/M425，高印量6,900張
□ 第17項：LaserJet Enterprise 600 M602dn/M603dn/M4555MFP，高印量24,000張
□ 第22項：LaserJet Pro M402n/M402dn，低印量3,100張
□ 第23項：LaserJet Pro M402n/M402dn，高印量9,000張
□ 第25項：LaserJet Pro M501dn/Enterprise M506dn/x，低印量9,000張
□ 第26項：LaserJet Pro M501dn/Enterprise M506dn/x，高印量18,000張
□ 第31項：LaserJet Pro M203dw/M227fdw，標準1,600張
□ 第32項：LaserJet Pro M203dw/M227fdw，高印量3,500張
□ 第33項：LaserJet Pro M12a/M12w/MFP M26a/M26nw，1,000張
□ 第50項：LaserJet Enterprise M607dn/M608dn，標準11,000張
□ 第51項：LaserJet Enterprise M608dn，高印量25,000張
□ 第52項：LaserJet Pro M404dn/MFP M428fdn，標準3,000張
□ 第53項：LaserJet Pro M404dn/MFP M428fdn，高印量10,000張
□ 第63項：LaserJet Pro M15w/M28w，1,000張
□ 第64項：LJ M610/M611/M612/M634/M635/M636，標準10,500張
□ 第65項：LJ M611/M612/M634/M635/M636，高印量25,200張
□ 第66項：LaserJet Enterprise M507/MFP M528，標準5,000張
□ 第67項：LaserJet Enterprise M507/MFP M528，高印量10,000張

【彩色雷射印表機/事務機】
□ 第10項：LaserJet Pro 400 Color M451/M475（黑色），高印量4,000張
□ 第11項：LaserJet Pro 400 Color M451/M475（藍色），2,600張
□ 第12項：LaserJet Pro 400 Color M451/M475（紅色），2,600張
□ 第13項：LaserJet Pro 400 Color M451/M475（黃色），2,600張
□ 第19項：Color LaserJet Enterprise CP5525dn（藍色），15,000張
□ 第20項：Color LaserJet Enterprise CP5525dn（紅色），15,000張
□ 第21項：Color LaserJet Enterprise CP5525dn（黃色），15,000張
□ 第27項：Color LaserJet Pro MFP M377dw/M452/M477系列（黑色），2,300張
□ 第34~37項：Color LaserJet Pro M154nw/MFP M181fw（黑/藍/紅/黃），900~1,100張
□ 第38~41項：Color LaserJet Pro M254dw/MFP M281dw（黑/藍/紅/黃），高印量2,500~3,200張
□ 第43項：Color LaserJet Enterprise M552dn/M553dn系列（黑色），高印量12,500張
□ 第45項：Color LaserJet Enterprise M552dn/M553dn系列（藍色），高印量9,500張
□ 第47項：Color LaserJet Enterprise M552dn/M553dn系列（紅色），高印量9,500張
□ 第49項：Color LaserJet Enterprise M552dn/M553dn系列（黃色），高印量9,500張
□ 第54~57項：Color LaserJet Pro M454dn/MFP M479fdw（黑/藍/紅/黃），高印量6,000~7,500張

五、訂購數量限制：
• 單筆訂購限1~60支

六、注意事項：
(一) 本品項為【環保標章產品】，符合機關綠色採購規定。
(二) 請確認現有設備機型後再選擇適用耗材。
(三) 部分項次已廢標，訂購前請至政府電子採購網確認有效品項。

七、其他條件：
(一) 本案採共同供應契約採購，請至政府電子採購網查詢適用廠商及完整品項清單。
(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        # ============ 共同供應契約範本 (LP5-113046 個人電腦) ============
        "💻 共契：個人電腦主機-一般型 (第1組)": {
            "category": "資訊設備類",
            "budget_hint": 35000,
            "required_documents": ["出廠證明", "原廠保證書", "保固書", "環境部廢資訊物品回收清除處理費繳款證明"],
            "content": """一、品項名稱：個人電腦主機（一般型電腦）
二、數量：___台
三、共同供應契約資訊：
    契約編號：LP5-113046
    契約期間：113年11月01日起至114年10月31日止
    組別：第1組（個人電腦之主機）
    類型：一般型電腦

四、規格需求（請勾選項次）：
【Intel Core i3 系列】
□ 第1項：Intel Core i3-14100，8GB RAM，SSD 400GB + HDD 900GB
□ 第2項：Intel Core i3-14100，8GB RAM，SSD 400GB + HDD 900GB（規格同第1項）

【AMD Ryzen 5 系列】
□ 第3項：AMD Ryzen 5 7600/7600X，8GB RAM，SSD 400GB + HDD 900GB

【Intel Core i5 系列】
□ 第4項：Intel Core i5-14500，8GB RAM，SSD 400GB + HDD 900GB
□ 第5項：Intel Core i5-14500，8GB RAM，SSD 400GB + HDD 900GB（規格同第4項）

【AMD Ryzen 7 系列】
□ 第6項：AMD Ryzen 7 7700X，16GB RAM，SSD 400GB + HDD 900GB

【Intel Core i7 系列】
□ 第7項：Intel Core i7-14700，16GB RAM，SSD 400GB + HDD 900GB
□ 第8項：Intel Core i7-14700，16GB RAM，SSD 400GB + HDD 900GB（規格同第7項）

五、基本規格（各項次通用）：
(一) 作業系統：Windows 11 Professional 中文版（含）以上
(二) 記憶體規格：DDR5 4800MHz（含）以上，傳輸速率 4400MT/s（含）以上
(三) 硬碟：M.2 PCIe SSD 400GB + SATA HDD 900GB
(四) 光碟機：DVD/CD 複合式燒錄光碟機（內建或外接）
(五) 讀卡機：IC卡讀卡機（可讀自然人憑證）+ 記憶卡讀卡機（SD/Micro SD）
(六) 顯示介面：HDMI/DVI/DP/D-Sub/USB-C 任2個（含）以上
(七) 網路：100/1000Mbps Ethernet，RJ-45
(八) 電源：180W（含）以上，80 PLUS 銅牌（含）以上認證
(九) 機殼：平躺式或直立式，可安裝全高 PCIe 介面卡
(十) 附件：中英文鍵盤、光學滑鼠（含滑鼠墊）

六、處理器詳細規格：
【Intel Core i3-14100】
• 第14代（含）以上，12MB Smart Cache，P-core 4個，8執行緒，最大超頻 4.7GHz，內建 UHD 730
• 晶片組：Intel B760/Q670/W680（含以上）

【AMD Ryzen 5 7600/7600X】
• L3快取 32MB，6核心，12執行緒，最大超頻 5.1GHz，內建 Radeon Graphics
• 晶片組：AMD A620/B650（含以上）

【Intel Core i5-14500】
• 第14代（含）以上，24MB Smart Cache，P-core 6個，20執行緒，最大超頻 4.8GHz，內建 UHD 770
• 晶片組：Intel B760/Q670/W680（含以上）

【AMD Ryzen 7 7700X】
• L3快取 32MB，8核心，16執行緒，最大超頻 5.4GHz，內建 Radeon Graphics
• 晶片組：AMD A620/B650（含以上）

【Intel Core i7-14700】
• 第14代（含）以上，33MB Smart Cache，20核心（P-core 8個），28執行緒，最大超頻 5.4GHz，內建 UHD 770
• 晶片組：Intel Q670/W680（含以上），支援 Intel vPro Enterprise

七、保固服務：依共同供應契約條款辦理。

八、其他條件：
(一) 本案採共同供應契約採購，請至政府電子採購網查詢適用廠商。
(二) 投標廠商須檢附環境部廢資訊物品回收清除處理費繳款證明。
(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "💻 共契：個人電腦主機-企業型 (第1組)": {
            "category": "資訊設備類",
            "budget_hint": 40000,
            "required_documents": ["出廠證明", "原廠保證書", "保固書", "環境部廢資訊物品回收清除處理費繳款證明"],
            "content": """一、品項名稱：個人電腦主機（企業型電腦）
二、數量：___台
三、共同供應契約資訊：
    契約編號：LP5-113046
    契約期間：113年11月01日起至114年10月31日止
    組別：第1組（個人電腦之主機）
    類型：企業型電腦

四、規格需求（請勾選項次）：
【Intel Core i3 系列】
□ 第9項：Intel Core i3-14100，8GB RAM，SSD 400GB + HDD 900GB

【Intel Core i5 系列】
□ 第10項：Intel Core i5-14500，8GB RAM，SSD 400GB + HDD 900GB
□ 第11項：Intel Core i5-14500，8GB RAM，SSD 400GB + HDD 900GB（規格同第10項）

【Intel Core i7 系列】
□ 第12項：Intel Core i7-14700，16GB RAM，SSD 400GB + HDD 900GB
□ 第13項：Intel Core i7-14700，16GB RAM，SSD 400GB + HDD 900GB（規格同第12項）

五、基本規格（各項次通用）：
(一) 作業系統：Windows 11 Professional 中文版（含）以上
(二) 記憶體規格：DDR5 4800MHz（含）以上，傳輸速率 4400MT/s（含）以上
(三) 硬碟：M.2 PCIe SSD 400GB + SATA HDD 900GB
(四) 光碟機：DVD/CD 複合式燒錄光碟機（內建或外接）
(五) 讀卡機：IC卡讀卡機（可讀自然人憑證）+ 記憶卡讀卡機（SD/Micro SD）
(六) 顯示介面：HDMI/DVI/DP/D-Sub/USB-C 任2個（含）以上
(七) 網路：100/1000Mbps Ethernet，RJ-45
(八) 電源：330W（含）以下，80 PLUS 銅牌（含）以上認證
(九) 機殼：可直立或平躺，尺寸 14×36×44 或 20×22×35 cm（含）以下
(十) 附件：中英文鍵盤、光學滑鼠（含滑鼠墊）

六、處理器詳細規格：
【Intel Core i3-14100】
• 第14代（含）以上，12MB Smart Cache，P-core 4個，8執行緒，最大超頻 4.7GHz，內建 UHD 730
• 晶片組：Intel B760/Q670/W680（含以上）

【Intel Core i5-14500】
• 第14代（含）以上，24MB Smart Cache，P-core 6個，20執行緒，最大超頻 4.8GHz，內建 UHD 770
• 晶片組：Intel B760/Q670/W680（含以上）

【Intel Core i7-14700】
• 第14代（含）以上，33MB Smart Cache，20核心（P-core 8個），28執行緒，最大超頻 5.4GHz，內建 UHD 770
• 晶片組：Intel Q670/W680（含以上），支援 Intel vPro Enterprise

七、保固服務：依共同供應契約條款辦理。

八、其他條件：
(一) 本案採共同供應契約採購，請至政府電子採購網查詢適用廠商。
(二) 投標廠商須檢附環境部廢資訊物品回收清除處理費繳款證明。
(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "💻 共契：個人電腦主機-迷你電腦 (第1組)": {
            "category": "資訊設備類",
            "budget_hint": 30000,
            "required_documents": ["出廠證明", "原廠保證書", "保固書", "環境部廢資訊物品回收清除處理費繳款證明"],
            "content": """一、品項名稱：個人電腦主機（迷你電腦）
二、數量：___台
三、共同供應契約資訊：
    契約編號：LP5-113046
    契約期間：113年11月01日起至114年10月31日止
    組別：第1組（個人電腦之主機）
    類型：迷你電腦

四、規格需求（請勾選項次）：
□ 第14項：Intel Core i5-14500，8GB RAM，SSD 400GB（無光碟機）

五、基本規格：
(一) 作業系統：Windows 11 Professional 中文版（含）以上
(二) 處理器：Intel Core i5-14500（第14代）
    • 24MB Smart Cache，P-core 6個，20執行緒
    • 最大超頻 4.8GHz，內建 UHD 770
    • 晶片組：Intel B760/Q670/W680（含以上）
(三) 記憶體：DDR5 4800MHz（含）以上，8GB，可擴充至 64GB
    • DDR5 DIMM 或 SoDIMM 插槽 2個（含）以上
(四) 硬碟：M.2 PCIe SSD 400GB（含）以上
(五) 顯示介面：HDMI/DVI/DP/D-Sub/USB-C 任2個（含）以上
(六) 網路：100/1000Mbps Ethernet，RJ-45
(七) USB：4個（含）以上
(八) 電源：外接式 AC/DC Adapter 160W（含）以下，或交換式電源 250W（含）以下
(九) 機殼：可直立或平躺，尺寸 8×21×21 cm（含）以下
(十) 音效：音源或耳機插孔（內建或外接）
(十一) 附件：中英文鍵盤、光學滑鼠（含滑鼠墊）

六、免附項目：
• 光碟機（免附）
• 讀卡機（免附）

七、保固服務：依共同供應契約條款辦理。

八、其他條件：
(一) 本案採共同供應契約採購，請至政府電子採購網查詢適用廠商。
(二) 投標廠商須檢附環境部廢資訊物品回收清除處理費繳款證明。
(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "🖥️ 共契：電腦顯示器-標準型 (第2組)": {
            "category": "資訊設備類",
            "budget_hint": 6000,
            "required_documents": ["出廠證明", "原廠保證書", "保固書", "環境部廢資訊物品回收清除處理費繳款證明"],
            "content": """一、品項名稱：個人電腦顯示器（標準型）
二、數量：___台
三、共同供應契約資訊：
    契約編號：LP5-113046
    契約期間：113年11月01日起至114年10月31日止
    組別：第2組（個人電腦之顯示器）
    類型：標準型液晶顯示器

四、規格需求（請勾選項次）：
【21.4吋（含）以上】
□ 第1項：21.4吋 IPS/PLS/VA 面板，1920×1080，無防刮玻璃
□ 第2項：21.4吋 IPS/PLS/VA 面板，1920×1080，含防刮玻璃（7H）

【23.5吋（含）以上】
□ 第3項：23.5吋 IPS/PLS/VA 面板，1920×1080，無防刮玻璃
□ 第4項：23.5吋 IPS/PLS/VA 面板，1920×1080，含防刮玻璃（7H）

【26.5吋（含）以上】
□ 第5項：26.5吋 IPS/PLS/VA 面板，1920×1080，無防刮玻璃
□ 第6項：26.5吋 IPS/PLS/VA 面板，1920×1080，含防刮玻璃（7H）

五、基本規格（各項次通用）：
(一) 面板類型：IPS/PLS/VA 面板，LED 背光模組 TFT-LCD
(二) 解析度：1920×1080 @60Hz（含）以上
(三) 可視角度：水平/垂直 178°（含）以上（CR≧10）
(四) 對比率：1,000:1（含）以上（典型值）
(五) 亮度：250 cd/m²（含）以上（典型值）
(六) 反應時間：10ms（含）以下（Tr+Tf 或 GTG）
(七) 色彩數目：1670萬色（含）以上
(八) 訊號輸入：D-Sub/DVI-D/HDMI/DP/USB-C 任2個（含）以上
(九) OSD 視控調整功能
(十) 低藍光技術（硬體或軟體）

六、防刮玻璃選項（第2、4、6項）：
• 抗眩光（AG）霧面 SiO2 鍍膜，硬度 7H（含）以上
• 或抗反射（AR）雙面雙層鍍膜，硬度 7H（含）以上
• 須檢附防刮玻璃製造廠檢查報告

七、保固服務：依共同供應契約條款辦理。

八、其他條件：
(一) 本案採共同供應契約採購，請至政府電子採購網查詢適用廠商。
(二) 投標廠商須檢附環境部廢資訊物品回收清除處理費繳款證明。
(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "🖥️ 共契：電腦顯示器-可旋轉型 (第2組)": {
            "category": "資訊設備類",
            "budget_hint": 8000,
            "required_documents": ["出廠證明", "原廠保證書", "保固書", "環境部廢資訊物品回收清除處理費繳款證明"],
            "content": """一、品項名稱：個人電腦顯示器（可直立旋轉型）
二、數量：___台
三、共同供應契約資訊：
    契約編號：LP5-113046
    契約期間：113年11月01日起至114年10月31日止
    組別：第2組（個人電腦之顯示器）
    類型：可直立旋轉液晶顯示器

四、規格需求（請勾選項次）：
【21.4吋（含）以上 可旋轉】
□ 第7項：21.4吋 IPS/PLS/VA 面板，1920×1080，可旋轉，無防刮玻璃
□ 第8項：21.4吋 IPS/PLS/VA 面板，1920×1080，可旋轉，含防刮玻璃（7H）

【23.5吋（含）以上 可旋轉】
□ 第9項：23.5吋 IPS/PLS/VA 面板，1920×1080，可旋轉，無防刮玻璃
□ 第10項：23.5吋 IPS/PLS/VA 面板，1920×1080，可旋轉，含防刮玻璃（7H）

五、基本規格（各項次通用）：
(一) 面板類型：IPS/PLS/VA 面板，LED 背光模組 TFT-LCD
(二) 解析度：1920×1080 @60Hz（含）以上
(三) 可視角度：水平/垂直 178°（含）以上（CR≧10）
(四) 對比率：1,000:1（含）以上（典型值）
(五) 亮度：250 cd/m²（含）以上（典型值）
(六) 色彩飽和度：99% sRGB（含）以上 或 72% NTSC（含）以上
(七) 反應時間：10ms（含）以下（Tr+Tf 或 GTG）
(八) 色彩數目：1670萬色（含）以上
(九) 訊號輸入：D-Sub/DVI-D/HDMI/DP/USB-C 任3個（含）以上
(十) OSD 視控調整功能
(十一) 低藍光技術（硬體或軟體）

六、旋轉調整功能：
• 螢幕傾斜：-3°～+20°（含）以上
• 垂直旋轉：雙邊（順/逆時針）90°（含）以上
• 高度調整：100mm（含）以上

七、防刮玻璃選項（第8、10項）：
• 抗眩光（AG）或抗反射（AR）鍍膜，硬度 7H（含）以上
• 須檢附防刮玻璃製造廠檢查報告

八、保固服務：依共同供應契約條款辦理。

九、其他條件：
(一) 本案採共同供應契約採購，請至政府電子採購網查詢適用廠商。
(二) 投標廠商須檢附環境部廢資訊物品回收清除處理費繳款證明。
(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "🖥️ 共契：電腦顯示器-曲面/4K (第2組)": {
            "category": "資訊設備類",
            "budget_hint": 15000,
            "required_documents": ["出廠證明", "原廠保證書", "保固書", "環境部廢資訊物品回收清除處理費繳款證明"],
            "content": """一、品項名稱：個人電腦顯示器（曲面/4K解析度）
二、數量：___台
三、共同供應契約資訊：
    契約編號：LP5-113046
    契約期間：113年11月01日起至114年10月31日止
    組別：第2組（個人電腦之顯示器）
    類型：曲面螢幕 / 4K解析度螢幕

四、規格需求（請勾選項次）：
【曲面螢幕】
□ 第11項：曲面 26.5吋 IPS/PLS/VA 面板，曲率1800R以下，1920×1080

【4K解析度螢幕】
□ 第12項：4K 26.5吋 IPS/PLS/VA 面板，3840×2160
□ 第13項：4K 26.5吋 IPS/PLS/VA 面板，3840×2160，可旋轉，含RJ45網路
□ 第14項：4K 31.5吋 IPS/PLS/VA 面板，3840×2160

五、曲面螢幕規格（第11項）：
(一) 曲面面板：曲率 1800R（含）以下
(二) 面板類型：IPS/PLS/VA 面板，LED 背光模組
(三) 解析度：1920×1080 @60Hz（含）以上
(四) 可視角度：水平/垂直 178°（含）以上
(五) 對比率：1,000:1（含）以上
(六) 亮度：250 cd/m²（含）以上
(七) 訊號輸入：D-Sub/DVI-D/HDMI/DP/USB-C 任2個（含）以上
(八) 低藍光技術

六、4K螢幕規格（第12~14項）：
(一) 面板類型：IPS/PLS/VA 面板，LED 背光模組
(二) 解析度：3840×2160 @60Hz（含）以上
(三) 可視角度：水平/垂直 178°（含）以上
(四) 對比率：1,000:1（含）以上
(五) 亮度：250 cd/m²（含）以上
(六) 色彩飽和度：99% sRGB 或 72% NTSC（含）以上
(七) 色彩數目：10.73億色（含）以上
(八) 訊號輸入：HDMI 2.0/DP 1.2/USB-C 共3個（含）以上
(九) 低藍光技術

七、可旋轉4K螢幕附加規格（第13項）：
• 螢幕傾斜：-3°～+20°（含）以上
• 垂直旋轉：雙邊90°（含）以上
• 高度調整：120mm（含）以上
• 網路介面：內建或外接 RJ45
• USB-C：65W（含）以上輸出

八、保固服務：依共同供應契約條款辦理。

九、其他條件：
(一) 本案採共同供應契約採購，請至政府電子採購網查詢適用廠商。
(二) 投標廠商須檢附環境部廢資訊物品回收清除處理費繳款證明。
(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "🖥️ 共契：電腦顯示器-專業繪圖 (第2組)": {
            "category": "資訊設備類",
            "budget_hint": 18000,
            "required_documents": ["出廠證明", "原廠保證書", "保固書", "色彩校正報告", "環境部廢資訊物品回收清除處理費繳款證明"],
            "content": """一、品項名稱：個人電腦顯示器（專業繪圖）
二、數量：___台
三、共同供應契約資訊：
    契約編號：LP5-113046
    契約期間：113年11月01日起至114年10月31日止
    組別：第2組（個人電腦之顯示器）
    類型：專業繪圖液晶顯示器

四、規格需求（請勾選項次）：
□ 第15項：專業繪圖 23.5吋 IPS 面板，1920×1080，ΔE<2
□ 第16項：專業繪圖 26.5吋 IPS 面板，2560×1440，ΔE<2

五、專業繪圖規格（各項次通用）：
(一) 面板類型：IPS 面板（僅限 IPS），LED 背光模組
(二) 可視角度：水平/垂直 178°（含）以上（CR≧10）
(三) 對比率：1,000:1（含）以上（典型值）
(四) 色彩準確性：ΔE (Delta E) < 2【須提供色彩校正報告】
(五) 色彩飽和度：99% sRGB（含）以上
(六) 反應時間：10ms（含）以下（Tr+Tf 或 GTG）
(七) 色彩數目：1670萬色（含）以上
(八) 訊號輸入：D-Sub/DVI-D/HDMI/DP/USB-C 任3個（含）以上
(九) OSD 視控調整功能
(十) 低藍光技術（硬體或軟體）

六、各項次差異規格：
【第15項：23.5吋 Full HD】
• 尺寸：23.5吋（含）以上
• 解析度：1920×1080 @60Hz（含）以上
• 亮度：250 cd/m²（含）以上

【第16項：26.5吋 QHD】
• 尺寸：26.5吋（含）以上
• 解析度：2560×1440 @60Hz（含）以上
• 亮度：350 cd/m²（含）以上

七、保固服務：依共同供應契約條款辦理。

八、其他條件：
(一) 本案採共同供應契約採購，請至政府電子採購網查詢適用廠商。
(二) 投標廠商須檢附環境部廢資訊物品回收清除處理費繳款證明。
(三) 須提供色彩校正報告。
(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "🖥️ 共契：電腦顯示器-內建視訊 (第2組)": {
            "category": "資訊設備類",
            "budget_hint": 12000,
            "required_documents": ["出廠證明", "原廠保證書", "保固書", "環境部廢資訊物品回收清除處理費繳款證明"],
            "content": """一、品項名稱：個人電腦顯示器（內建視訊）
二、數量：___台
三、共同供應契約資訊：
    契約編號：LP5-113046
    契約期間：113年11月01日起至114年10月31日止
    組別：第2組（個人電腦之顯示器）
    類型：內建視訊液晶顯示器

四、規格需求（請勾選項次）：
□ 第17項：內建視訊 23.5吋 IPS/PLS/VA 面板，1920×1080，200萬畫素攝影機
□ 第18項：內建視訊 26.5吋 IPS/PLS/VA 面板，1920×1080，200萬畫素攝影機

五、基本規格（各項次通用）：
(一) 面板類型：IPS/PLS/VA 面板，LED 背光模組 TFT-LCD
(二) 解析度：1920×1080 @60Hz（含）以上
(三) 可視角度：水平/垂直 178°（含）以上（CR≧10）
(四) 對比率：1,000:1（含）以上（典型值）
(五) 亮度：250 cd/m²（含）以上（典型值）
(六) 反應時間：10ms（含）以下（Tr+Tf 或 GTG）
(七) 色彩數目：1670萬色（含）以上
(八) 訊號輸入：D-Sub/DVI-D/HDMI/DP/USB-C 任3個（含）以上
(九) OSD 視控調整功能
(十) 低藍光技術（硬體或軟體）

六、內建視訊功能：
• 視訊攝影機：200萬畫素（含）以上
• 內建麥克風
• 內建喇叭：2W × 2（含）以上

七、各項次差異規格：
【第17項】尺寸：23.5吋（含）以上
【第18項】尺寸：26.5吋（含）以上

八、保固服務：依共同供應契約條款辦理。

九、其他條件：
(一) 本案採共同供應契約採購，請至政府電子採購網查詢適用廠商。
(二) 投標廠商須檢附環境部廢資訊物品回收清除處理費繳款證明。
(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        # ============ LP5-113046 第3組 筆記型電腦 ============
        "💻 共契：筆記型電腦-高階觸控翻轉 (第3組)": {
            "category": "資訊設備類",
            "budget_hint": 45000,
            "required_documents": ["出廠證明", "原廠保證書", "保固書", "環境部廢資訊物品回收清除處理費繳款證明"],
            "content": """一、品項名稱：筆記型電腦（高階觸控360度翻轉）
二、數量：___台
三、共同供應契約資訊：
    契約編號：LP5-113046
    組別：第3組（筆記型電腦）

四、規格需求（請勾選項次）：
□ 第1項：13吋觸控360度翻轉 Intel Core Ultra 5（附觸控筆）
□ 第2項：14吋觸控360度翻轉 Intel Core Ultra 5（附觸控筆）

五、處理器規格（Intel Core Ultra 5）：
• 12MB（含）以上 Intel Smart Cache
• 處理器核心數 12個（含）以上
• 執行緒數量 14個（含）以上
• 最大超頻 4.3GHz（含）以上
• 內建 Intel 圖形顯示晶片

六、顯示器規格：
• 螢幕可翻轉角度：360度
• 具備多點觸控功能
• IPS 或 WVA 面板，亮度 300nits（含）以上（第1項）
• 面板色彩深度：6位元（含）以上
• 最大解析度：1920×1080（含）以上

七、基本規格：
(一) 作業系統：Windows 11 Professional 中文版（含）以上
(二) 記憶體：DDR4 3200MT/s 或 DDR5 4800MT/s（含）以上，16GB（含）以上
(三) 儲存裝置：M.2 PCIe 4.0 SSD 400GB（含）以上
(四) 網路：Wi-Fi 6 (802.11ax)（含）以上，內建或外接 Ethernet
(五) I/O：USB 3.2 Type-C 或 Thunderbolt 4.0 × 1 + USB 3.2 Type-A × 1，共3個以上
(六) 附件：原廠觸控筆、背提兩用保護袋、光學滑鼠

八、重量限制：
• 第1項：1505公克（含）以下
• 第2項：1700公克（含）以下

九、電池及保固：
• 內建鋰離子電池，保固期3年
• 原廠充電器（支援 110V/220V AC）

(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "💻 共契：筆記型電腦-輕薄型 (第3組)": {
            "category": "資訊設備類",
            "budget_hint": 40000,
            "required_documents": ["出廠證明", "原廠保證書", "保固書", "環境部廢資訊物品回收清除處理費繳款證明"],
            "content": """一、品項名稱：筆記型電腦（輕薄型）
二、數量：___台
三、共同供應契約資訊：
    契約編號：LP5-113046
    組別：第3組（筆記型電腦）

四、規格需求（請勾選項次）：
□ 第3項：14吋輕薄筆電 Intel Core Ultra 5（重量 1505g 以下）

五、處理器規格（Intel Core Ultra 5）：
• 12MB（含）以上 Intel Smart Cache
• 處理器核心數 12個（含）以上
• 執行緒數量 14個（含）以上
• 最大超頻 4.3GHz（含）以上
• 內建 Intel 圖形顯示晶片

六、顯示器規格：
• 尺寸：14吋（含）以上，14.99吋（含）以下
• IPS 或 WVA 面板
• 面板色彩深度：6位元（含）以上
• 最大解析度：1920×1080（含）以上

七、基本規格：
(一) 作業系統：Windows 11 Professional 中文版（含）以上
(二) 記憶體：DDR4 3200MT/s 或 DDR5 4800MT/s（含）以上，16GB（含）以上
(三) 儲存裝置：M.2 PCIe 4.0 SSD 400GB（含）以上
(四) 網路：Wi-Fi 6 (802.11ax)（含）以上，內建或外接 Ethernet
(五) I/O：USB 介面 2個（含）以上
(六) 附件：背提兩用保護袋、光學滑鼠

八、重量限制：1505公克（含）以下

九、電池及保固：
• 內建鋰離子電池，保固期3年
• 原廠充電器（支援 110V/220V AC）

(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "💻 共契：筆記型電腦-Apple MacBook (第3組)": {
            "category": "資訊設備類",
            "budget_hint": 50000,
            "required_documents": ["出廠證明", "原廠保證書", "保固書", "環境部廢資訊物品回收清除處理費繳款證明"],
            "content": """一、品項名稱：筆記型電腦（Apple MacBook）
二、數量：___台
三、共同供應契約資訊：
    契約編號：LP5-113046
    組別：第3組（筆記型電腦）

四、規格需求（請勾選項次）：
□ 第4項：13吋筆記型電腦 Apple Silicon M2

五、處理器規格（Apple Silicon M2 含以上）：
• 處理器核心數 8個（含）以上
• GPU 核心數 8個（含）以上
• 神經網路引擎核心數 16個（含）以上

六、顯示器規格：
• 尺寸：13吋（含）以上，13.99吋（含）以下
• P3 廣色域
• 最大解析度：2560×1600（含）以上
• Apple Silicon 晶片內建 GPU

七、基本規格：
(一) 作業系統：macOS 中文最新版
(二) 統一記憶體：16GB（含）以上
(三) 儲存裝置：SSD 200GB（含）以上
(四) 網路：Wi-Fi 6 (802.11ax)（含）以上，內建或外接 Ethernet
(五) 鍵盤：中英文鍵支援 macOS（含注音印刷字鍵）
(六) 附件：背提兩用保護袋、光學滑鼠

八、Apple 管理功能：
• 具備 Apple Business Manager 或 Apple School Manager 自動歸戶能力

九、電池及保固：
• 內建鋰離子電池，保固期3年
• 原廠充電器（支援 110V/220V AC）

(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "💻 共契：筆記型電腦-13/14吋標準型 (第3組)": {
            "category": "資訊設備類",
            "budget_hint": 35000,
            "required_documents": ["出廠證明", "原廠保證書", "保固書", "環境部廢資訊物品回收清除處理費繳款證明"],
            "content": """一、品項名稱：筆記型電腦（13/14吋標準型）
二、數量：___台
三、共同供應契約資訊：
    契約編號：LP5-113046
    組別：第3組（筆記型電腦）

四、規格需求（請勾選項次）：
【13吋】
□ 第5項：Intel Core Ultra 5
□ 第6項：Intel Core Ultra 7

【14吋 AMD】
□ 第7項：AMD Ryzen 5（7000系列）
□ 第10項：AMD Ryzen 7（7000系列）

【14吋 Intel 13代/Core】
□ 第8項：Intel Core i5-13xxx 或 Core 5 (Series 1&2)
□ 第11項：Intel Core i7-13xxx 或 Core 7 (Series 1&2)

【14吋 Intel Ultra】
□ 第9項：Intel Core Ultra 5
□ 第12項：Intel Core Ultra 7

【14吋 AI 筆電】
□ 第21項：Intel Core Ultra 228V/238V（NPU 40 TOPS 以上）

五、處理器規格摘要：
• Intel Core Ultra 5：12核心/14執行緒，最大超頻 4.3GHz
• Intel Core Ultra 7：12核心/14執行緒，最大超頻 4.8GHz
• AMD Ryzen 5：6核心/12執行緒，最大超頻 4.5GHz
• AMD Ryzen 7：8核心/16執行緒，最大超頻 4.5GHz

六、顯示器規格：
• 面板色彩深度：6位元（含）以上
• 最大解析度：1920×1080（含）以上

七、基本規格：
(一) 作業系統：Windows 11 Professional 中文版（含）以上
(二) 記憶體：DDR4/DDR5，16GB（含）以上（第21項為32GB）
(三) 儲存裝置：M.2 PCIe 4.0 SSD 400GB（含）以上
(四) 網路：Wi-Fi 6（含）以上，內建或外接 Ethernet
(五) I/O：USB 介面 2個（含）以上
(六) 附件：背提兩用保護袋、光學滑鼠

八、電池規格（第10~12、16~18項）：
• 內建鋰離子電池 42Whr（含）以上，保固期3年

(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "💻 共契：筆記型電腦-15/16吋標準型 (第3組)": {
            "category": "資訊設備類",
            "budget_hint": 38000,
            "required_documents": ["出廠證明", "原廠保證書", "保固書", "環境部廢資訊物品回收清除處理費繳款證明"],
            "content": """一、品項名稱：筆記型電腦（15/16吋標準型）
二、數量：___台
三、共同供應契約資訊：
    契約編號：LP5-113046
    組別：第3組（筆記型電腦）

四、規格需求（請勾選項次）：
【AMD 系列】
□ 第13項：AMD Ryzen 5（7000系列）
□ 第16項：AMD Ryzen 7（7000系列，無光碟機）

【Intel 13代/Core】
□ 第14項：Intel Core i5-13xxx 或 Core 5 (Series 1&2)
□ 第17項：Intel Core i7-13xxx 或 Core 7 (Series 1&2)

【Intel Ultra】
□ 第15項：Intel Core Ultra 5
□ 第18項：Intel Core Ultra 7

【獨立顯卡型】
□ 第19項：AMD Ryzen 7 7735HS + RTX 30/40系列（VRAM 4GB以上）
□ 第20項：Intel Core i5-13420H 或 Ultra 5 125H/135H + RTX 30/40系列

五、顯示器規格：
• 尺寸：15吋（含）以上
• 面板色彩深度：6位元（含）以上
• 最大解析度：1920×1080（含）以上

六、獨立顯卡規格（第19、20項）：
• 內建 Nvidia RTX 30或40系列獨立顯示晶片
• 顯示記憶體(VRAM) 4GB（含）以上

七、基本規格：
(一) 作業系統：Windows 11 Professional 中文版（含）以上
(二) 記憶體：DDR4/DDR5，16GB（含）以上
(三) 儲存裝置：M.2 PCIe 4.0 SSD 400GB（含）以上
(四) 網路：Wi-Fi 6（含）以上，內建或外接 Ethernet
(五) I/O：USB 介面 2個（含）以上
(六) 附件：背提兩用保護袋、光學滑鼠

八、電池規格（第16~18項）：
• 內建鋰離子電池 42Whr（含）以上，保固期3年

(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        # ============ LP5-113046 第4組 精簡型電腦 ============
        "💻 共契：精簡型電腦-Thin Client (第4組)": {
            "category": "資訊設備類",
            "budget_hint": 25000,
            "required_documents": ["出廠證明", "原廠保證書", "保固書"],
            "content": """一、品項名稱：精簡型電腦（Thin Client）
二、數量：___台
三、共同供應契約資訊：
    契約編號：LP5-113046
    組別：第4組（精簡型電腦）

四、規格需求（請勾選項次）：
□ 第1項：企業精簡 Thin Client 電腦

五、主要規格：
(一) 處理器：Intel 或 AMD 處理器，核心數 4個（含）以上，最大超頻 2.9GHz（含）以上
    • 散熱裝置採無風扇設計
(二) 主記憶體：4GB（含）以上
(三) 儲存：Flash/eMMC 32GB 或 SSD 128GB 或 SATA HDD 450GB（含）以上
(四) 網路：10/100/1000Mbps Ethernet × 1（含）以上
(五) 顯示：最高支援 4K (4096×2160)（含）以上
(六) USB：4個（含）以上
(七) 影像輸出：D-Sub/DVI/HDMI/DP 任2個（含）以上
(八) 音效：麥克風及耳機介面

六、軟體規格：
(一) 作業系統：Dell ThinOS / Windows 11 IoT Enterprise / Windows Embedded / Windows 11 中文專業版
(二) 支援作業系統故障即時復原功能
(三) 網路支援：TCP/IP with DNS and DHCP 或 RDP5.1+ 或 Citrix ICA6.2+ / XenDesktop 或 VMware View

七、附件：
• 外接式電源供應器
• 中英文 for Windows 鍵盤
• 光學滑鼠
• 彩色螢幕：標準配備不含，由顯示器商品項目下採購

(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "💻 共契：精簡型電腦-迷你PC (第4組)": {
            "category": "資訊設備類",
            "budget_hint": 30000,
            "required_documents": ["出廠證明", "原廠保證書", "保固書"],
            "content": """一、品項名稱：精簡型電腦（迷你PC）
二、數量：___台
三、共同供應契約資訊：
    契約編號：LP5-113046
    組別：第4組（精簡型電腦）

四、規格需求（請勾選項次）：
□ 第2項：企業精簡電腦 Intel Core i5-14代或Core (Series 1&2)
□ 第3項：企業精簡電腦 AMD Ryzen 5
□ 第4項：企業精簡電腦 Apple Silicon M4

五、處理器規格：
【第2項 Intel】
• 核心數 10個（含）以上
• 最大超頻 4.3GHz（含）以上
• 內建 Intel UHD/Intel Graphics

【第3項 AMD Ryzen 5】
• 核心數 6個（含）以上
• 最大超頻時脈 4.55GHz（含）以上
• 內建 AMD Radeon 660M Graphics

【第4項 Apple M4】
• 處理器核心數 10個（含）以上
• GPU 核心數 10個（含）以上

六、主要規格：
(一) 主記憶體：8GB（含）以上（第4項為16GB）
(二) 儲存：M.2 PCIe SSD 500GB（含）以上（第4項為200GB）
(三) 網路：10/100/1000Mbps Ethernet + Wi-Fi 6（含）以上
(四) USB：2個（含）以上
(五) 影像輸出：D-Sub/DVI/HDMI/DP/USB-C 任1個（含）以上
    ※USB-C 介面須提供轉接器

七、機身尺寸：
• 第2項：15×15×6(cm) 或 19×19×4(cm)（含）以下
• 第3項：15×15×6(cm) 或 19×19×3.5(cm)（含）以下
• 第4項：12.7×12.7×4.97(cm)（含）以下

八、作業系統：
• 第2~3項：Windows 11 中文專業版 或 Windows 10 IoT Enterprise LTSC
• 第4項：macOS 中文最新版（具備 Apple Business/School Manager 自動歸戶能力）

(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "💻 共契：精簡型電腦-All in One觸控 (第4組)": {
            "category": "資訊設備類",
            "budget_hint": 45000,
            "required_documents": ["出廠證明", "原廠保證書", "保固書"],
            "content": """一、品項名稱：精簡型電腦（All in One 觸控）
二、數量：___台
三、共同供應契約資訊：
    契約編號：LP5-113046
    組別：第4組（精簡型電腦）

四、規格需求（請勾選項次）：
【具備觸控功能】
□ 第5項：Intel Core i5-14代（23吋以上觸控）
□ 第6項：Intel Core i5-13420H 或 Ultra 5（23吋以上觸控）

【無觸控功能】
□ 第7項：Intel Core i5-14代（23吋以上無觸控）
□ 第8項：Intel Core i5-13420H 或 Ultra 5（23吋以上無觸控）

五、處理器規格：
【第5、7項 Intel 14代 Core i5】
• 核心數 14個（含）以上，執行緒 20個（含）以上
• 最大超頻 4.8GHz（含）以上
• 內建 Intel UHD Graphics 或 Iris Xe Graphics

【第6、8項 Intel 13代 i5 或 Ultra 5】
• 核心數 8個（含）以上，執行緒 12個（含）以上
• 最大超頻 4.3GHz（含）以上
• 內建 Intel UHD/Arc Graphics

六、主要規格：
(一) 主記憶體：DDR5 4800MT/s（含）以上，8GB（含）以上
(二) 儲存：M.2 PCIe SSD 400GB（含）以上
(三) 網路：10/100/1000Mbps Ethernet + Wi-Fi 6（含）以上
(四) USB：2個（含）以上（含 Type-C × 1）

七、螢幕規格：
• 尺寸：23吋（含）以上 Full HD 1080P
• 解析度：1920×1080（含）以上
• 第5、6項：具備多點觸控功能
• 第7、8項：無觸控功能

八、作業系統：
• Windows 11 中文專業版（含）以上

(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "💻 共契：精簡型電腦-Windows行動載具 (第4組)": {
            "category": "資訊設備類",
            "budget_hint": 20000,
            "required_documents": ["出廠證明", "原廠保證書", "保固書"],
            "content": """一、品項名稱：精簡型電腦（Windows 行動載具）
二、數量：___台
三、共同供應契約資訊：
    契約編號：LP5-113046
    組別：第4組（精簡型電腦）

四、規格需求（請勾選項次）：
□ 第9項：入門級 Windows 行動載具（11.6吋以上）

五、主要規格：
(一) 處理器：Intel 或 AMD 處理器，核心數 4個（含）以上，最大超頻 2.8GHz（含）以上
(二) 主記憶體：8GB（含）以上
(三) 儲存：SSD/UFS/eMMC 128GB（含）以上
(四) 螢幕：11.6吋（含）以上觸控彩色螢幕，解析度 1366×768（含）以上
(五) 網路：Wi-Fi 5 (802.11ac)（含）以上 + 藍芽
(六) USB：2個（含）以上
(七) 視訊：內建 HD (720p)（含）以上視訊鏡頭
(八) 音效：內建喇叭及麥克風
(九) 鍵盤：原廠鍵盤（可拆式或不可拆式均可）

六、電源：
• 內建充電鋰離子電池
• 電源充電器 1個（含）以上

七、作業系統：
• Windows 11 中文版（含）以上

(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "💻 共契：精簡型電腦-Chromebook (第4組)": {
            "category": "資訊設備類",
            "budget_hint": 18000,
            "required_documents": ["出廠證明", "原廠保證書", "保固書"],
            "content": """一、品項名稱：精簡型電腦（Chromebook）
二、數量：___台
三、共同供應契約資訊：
    契約編號：LP5-113046
    組別：第4組（精簡型電腦）

四、規格需求（請勾選項次）：
□ 第10項：入門級 Chromebook（10吋以上）
□ 第11項：Chromebook 360度翻轉（11.6吋以上）
□ 第12項：Chromebook（14吋以上）

五、處理器規格：
【第10項】MediaTek 或 Qualcomm 處理器，核心數 2個（含）以上
【第11項】AMD 或 Intel 處理器，核心數 2個（含）以上
【第12項】AMD 或 Intel 處理器，核心數 4個（含）以上

六、主要規格：
(一) 主記憶體：8GB（含）以上
(二) 儲存：SSD/eMMC 64GB 或 SATA HDD 950GB（含）以上
(三) 螢幕（觸控）：
    • 第10項：10吋（含）以上，1366×768（含）以上
    • 第11項：11.6吋（含）以上，1366×768（含）以上，可360度翻轉
    • 第12項：14吋（含）以上，1920×1080（含）以上
(四) 網路：Wi-Fi 6 (802.11ax)（含）以上 + 藍芽
(五) USB：
    • 第10項：1個（含）以上
    • 第11項：2個（含）以上（USB 3.0 × 1）
    • 第12項：4個（含）以上（USB 3.0 × 3）
(六) 視訊：內建 HD (720p)（含）以上視訊鏡頭
(七) 讀卡機：內建或外接 SD/MicroSD 讀卡機（第11、12項）

七、作業系統：
• ChromeOS 最新版本

(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        # ============ LP5-113046 第5組 顯示卡 ============
        "🎮 共契：專業繪圖卡-NVIDIA RTX (第5組)": {
            "category": "資訊設備類",
            "budget_hint": 50000,
            "required_documents": ["出廠證明", "原廠保證書", "保固書"],
            "content": """一、品項名稱：專業繪圖卡（NVIDIA RTX 系列）
二、數量：___張
三、共同供應契約資訊：
    契約編號：LP5-113046
    組別：第5組（顯示卡）

四、規格需求（請勾選項次）：
□ 第1項：NVIDIA RTX A400 4GB
□ 第2項：NVIDIA RTX A1000 8GB
□ 第3項：NVIDIA RTX 2000 ADA 16GB
□ 第4項：NVIDIA RTX 4000 ADA 20GB
□ 第5項：NVIDIA RTX 5000 ADA 32GB
□ 第6項：NVIDIA RTX 6000 ADA 48GB

五、各項次規格摘要：

【第1項 RTX A400】
• VRAM：4GB GDDR6（含）以上
• CUDA 核心：768（含）以上
• 記憶體頻寬：96GB/秒（含）以上
• 輸出：4組 Mini DisplayPort 1.4（含）以上

【第2項 RTX A1000】
• VRAM：8GB GDDR6（含）以上
• CUDA 核心：2,304（含）以上
• 記憶體頻寬：192GB/秒（含）以上
• 輸出：4組 Mini DisplayPort 1.4（含）以上

【第3項 RTX 2000 ADA】
• VRAM：16GB GDDR6（含）以上
• CUDA 核心：2,816（含）以上
• 記憶體頻寬：224GB/秒（含）以上
• 輸出：4組 Mini DisplayPort 1.4（含）以上

【第4項 RTX 4000 ADA】
• VRAM：20GB GDDR6（含）以上
• CUDA 核心：6,144（含）以上
• 記憶體頻寬：360GB/秒（含）以上
• 輸出：4組 DisplayPort 1.4（含）以上

【第5項 RTX 5000 ADA】
• VRAM：32GB GDDR6（含）以上
• CUDA 核心：12,800（含）以上
• 記憶體頻寬：576GB/秒（含）以上
• 輸出：4組 DisplayPort 1.4（含）以上

【第6項 RTX 6000 ADA】
• VRAM：48GB GDDR6（含）以上
• CUDA 核心：18,176（含）以上
• 記憶體頻寬：960GB/秒（含）以上
• 輸出：4組 DisplayPort 1.4（含）以上

六、共同規格：
• 介面：支援 PCI Express 4.0（含）以上

(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        # ============ LP5-113046 第6組 平板電腦 ============
        "📱 共契：平板電腦-Android入門/中階 (第6組)": {
            "category": "資訊設備類",
            "budget_hint": 15000,
            "required_documents": ["出廠證明", "原廠保證書", "保固書"],
            "content": """一、品項名稱：平板電腦（Android 入門/中階）
二、數量：___台
三、共同供應契約資訊：
    契約編號：LP5-113046
    組別：第6組（平板電腦）

四、規格需求（請勾選項次）：
□ 第1項：入門級 Android 平板（10吋 1920×1200）
□ 第2項：中階 Android 平板（10吋 1920×1200，附觸控筆）

五、處理器規格：
【第1項】8核心（含）以上，最高時脈 2.0GHz（含）以上
【第2項】8核心（含）以上，最高時脈 2.3GHz（含）以上

六、主要規格：
(一) 主記憶體：4GB（含）以上
(二) 儲存：內建 64GB（含）以上
(三) 螢幕：10吋（含）以上觸控彩色螢幕，1920×1200（含）以上
(四) 網路：Wi-Fi 5 (802.11ac)（含）以上

七、附件：
• 原廠充電器
• 全覆式保護套
• 第2項：附原廠觸控筆 1支

八、作業系統：
• Android 11.0（含）以上中文版
• 支援作業系統故障即時復原出廠設定值功能

(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "📱 共契：平板電腦-Android高階 (第6組)": {
            "category": "資訊設備類",
            "budget_hint": 30000,
            "required_documents": ["出廠證明", "原廠保證書", "保固書"],
            "content": """一、品項名稱：平板電腦（Android 高階）
二、數量：___台
三、共同供應契約資訊：
    契約編號：LP5-113046
    組別：第6組（平板電腦）

四、規格需求（請勾選項次）：
□ 第3項：高階 Android 平板（11吋 2560×1600，附鍵盤皮套及觸控筆）

五、處理器規格：
• 8核心（含）以上，最高時脈 2.9GHz（含）以上

六、主要規格：
(一) 主記憶體：8GB（含）以上
(二) 儲存：內建 128GB（含）以上
(三) 螢幕：11吋（含）以上觸控彩色螢幕，2560×1600（含）以上
(四) 網路：Wi-Fi 5 (802.11ac)（含）以上

七、附件：
• 原廠充電器
• 原廠觸控筆 1支
• 原廠書本式鍵盤皮套

八、作業系統：
• Android 11.0（含）以上中文版
• 支援作業系統故障即時復原出廠設定值功能

(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "📱 共契：平板電腦-iPad (第6組)": {
            "category": "資訊設備類",
            "budget_hint": 25000,
            "required_documents": ["出廠證明", "原廠保證書", "保固書"],
            "content": """一、品項名稱：平板電腦（iPad）
二、數量：___台
三、共同供應契約資訊：
    契約編號：LP5-113046
    組別：第6組（平板電腦）

四、規格需求（請勾選項次）：
□ 第4項：iPad mini（8.3吋 2266×1488）- Apple A17 Pro（含）以上
□ 第5項：iPad（10.9吋 2360×1640）- Apple A14 仿生（含）以上
□ 第6項：iPad Pro（13吋 2732×2048）- Apple M2（含）以上，附鍵盤及觸控筆

五、處理器規格：
【第4項 iPad mini】Apple A17 Pro 晶片（含）以上
【第5項 iPad】Apple A14 仿生晶片（含）以上
【第6項 iPad Pro】Apple M2 晶片（含）以上

六、主要規格：
(一) 儲存：
    • 第4項：128GB（含）以上
    • 第5項：64GB（含）以上
    • 第6項：128GB（含）以上
(二) 網路：Wi-Fi 6 (802.11ax)（含）以上
(三) 安全：內建指紋辨識感應器（Touch ID）

七、附件：
• 原廠充電器
• 第4、5項：全覆式保護套
• 第6項：原廠巧控鍵盤（使用時是鍵盤，不用時保護機身正反面）+ 原廠觸控筆

八、Apple 管理功能：
• 具備 Apple Business Manager 或 Apple School Manager 自動歸戶能力

九、作業系統：
• iPadOS 中文最新版

十、Apple Pencil（注意事項）：
• 第4、5項支援 Apple Pencil，但本項次不包含，如有需求請另行採購

(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "📱 共契：平板電腦-Windows (第6組)": {
            "category": "資訊設備類",
            "budget_hint": 35000,
            "required_documents": ["出廠證明", "原廠保證書", "保固書"],
            "content": """一、品項名稱：平板電腦（Windows）
二、數量：___台
三、共同供應契約資訊：
    契約編號：LP5-113046
    組別：第6組（平板電腦）

四、規格需求（請勾選項次）：
□ 第7項：Windows 平板（10吋 1920×1280，附鍵盤）- Intel N200
□ 第8項：Windows 平板（13吋 2880×1920，附鍵盤及觸控筆）- Intel Core Ultra 5

五、處理器規格：
【第7項】Intel N200 系列，核心數 4個（含）以上，最大超頻 3.7GHz（含）以上
【第8項】Intel Core Ultra 5，核心數 12個（含）以上，執行緒 14個（含）以上，最大超頻 4.4GHz（含）以上

六、主要規格：
(一) 主記憶體：8GB（含）以上
(二) 儲存：
    • 第7項：UFS 或 SSD 128GB（含）以上
    • 第8項：SSD 256GB（含）以上
(三) 螢幕（觸控）：
    • 第7項：10吋（含）以上，1920×1280（含）以上
    • 第8項：13吋（含）以上，2880×1920（含）以上
(四) 網路：Wi-Fi 6 (802.11ax)（含）以上
(五) 安全：TPM 2.0（含）以上
    • 第8項另具 Windows Hello 生物特徵識別（指紋或人臉辨識）
(六) USB：Type-C 1個（含）以上

七、附件：
• 原廠充電器
• 原廠鍵盤
• 第8項：感壓筆觸 4096階（含）以上原廠觸控筆

八、作業系統：
• Windows 11 中文專業版最新版
• 支援作業系統故障即時復原出廠設定值功能

(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        # ============ LP5-113046 第7組 彩色數位相機及數位攝影機 ============
        "📷 共契：數位相機-輕巧型 (第7組)": {
            "category": "資訊設備類",
            "budget_hint": 8000,
            "required_documents": ["出廠證明", "原廠保證書", "保固書"],
            "content": """一、品項名稱：數位相機（輕巧型）
二、數量：___台
三、共同供應契約資訊：
    契約編號：LP5-113046
    組別：第7組（彩色數位相機及數位攝影機）

四、規格需求（請勾選項次）：
□ 第1項：1600萬畫素輕巧型數位相機

五、主要規格：
(一) 機型：彩色數位自動對焦相機
(二) 畫素：1600萬畫素（含）以上
(三) 最大解析度：4000×3000 畫素（含）以上
(四) 顯示器：內建 2.7吋（含）以上彩色液晶顯示器
(五) 儲存媒體：可抽換式記憶卡 64GB（含）以上
(六) 傳輸介面：USB（附傳輸線）
(七) 對焦/曝光：自動對焦、自動曝光
(八) 光學變焦：4倍（含）以上光學變焦
(九) 附屬功能：自拍、閃光燈、錄影
(十) 支援 Windows 11（含）以上

六、附件：
• 相機包或相機保護套

(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "📷 共契：數位相機-無反單眼 (第7組)": {
            "category": "資訊設備類",
            "budget_hint": 40000,
            "required_documents": ["出廠證明", "原廠保證書", "保固書"],
            "content": """一、品項名稱：數位相機（無反單眼）
二、數量：___台
三、共同供應契約資訊：
    契約編號：LP5-113046
    組別：第7組（彩色數位相機及數位攝影機）

四、規格需求（請勾選項次）：
□ 第2項：2000萬畫素 4/3吋感光元件無反單眼（含12-32mm變焦鏡頭）
□ 第3項：2000萬畫素 APS-C 無反單眼（含原廠變焦鏡頭）
□ 第4項：2400萬畫素 APS-C 中階無反單眼（含 SELP1650 變焦鏡頭）
□ 第5項：2400萬畫素 APS-C 高階無反單眼（單機身不含鏡頭）
□ 第6項：2400萬畫素全片幅無反單眼（單機身不含鏡頭）
□ 第7項：4500萬畫素全片幅無反單眼（五軸防震，單機身不含鏡頭）

五、各項次規格摘要：

【第2項 4/3吋 2000萬畫素】
• 快門：1/16,000秒～60秒
• 連拍：10張/秒（含）以上
• 4K錄影、五軸防手震、Wi-Fi

【第3項 APS-C 2000萬畫素】
• 快門：1/4,000秒～30秒（B快門）
• 連拍：11張/秒（含）以上
• 4K錄影

【第4項 APS-C 2400萬畫素】
• 快門：1/4,000秒～30秒（B快門）
• 連拍：11張/秒（含）以上
• 4K錄影、Wi-Fi

【第5項 APS-C 高階 2400萬畫素】
• 電子觀景窗、3.2吋觸控翻轉螢幕
• 快門：1/8,000秒～30秒
• 連拍：4.5張/秒（含）以上
• 4K錄影、五軸五級防手震
• ISO 51200（含）以上

【第6項 全片幅 2400萬畫素】
• 電子觀景窗
• 快門：1/8,000秒～30秒
• 連拍：10張/秒（含）以上
• 4K錄影
• ISO 204800（含）以上

【第7項 全片幅 4500萬畫素】
• 電子觀景窗
• 快門：1/8,000秒～30秒
• 連拍：10張/秒（含）以上
• 4K錄影、五軸防手震
• 最大解析度：8192×5464 畫素（含）以上

六、共同規格：
• 儲存媒體：可抽換式記憶卡 64GB（含）以上
• 傳輸介面：USB（附傳輸線）、Wi-Fi
• 曝光方式：P/A/S/M
• 支援 Windows 11（含）以上

七、附件：
• 相機包或相機保護套

(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

        "📹 共契：數位攝影機-4K高畫質 (第7組)": {
            "category": "資訊設備類",
            "budget_hint": 50000,
            "required_documents": ["出廠證明", "原廠保證書", "保固書"],
            "content": """一、品項名稱：數位攝影機（4K 高畫質）
二、數量：___台
三、共同供應契約資訊：
    契約編號：LP5-113046
    組別：第7組（彩色數位相機及數位攝影機）

四、規格需求（請勾選項次）：
□ 第8項：4K 高畫質數位攝影機
□ 第9項：高階 4K 高畫質數位攝影機

五、各項次規格摘要：

【第8項 標準 4K】
• 影像感應器：CCD 或 CMOS
• 顯示器：3吋（含）以上觸控彩色液晶
• 儲存：可抽換式記憶卡/硬碟/Flash 128GB（含）以上
• 影像紀錄：動態 3840×2160（含）以上，靜態 800萬畫素（含）以上
• 光學變焦：20倍（含）以上
• 數位變焦：250倍（含）以上
• 連接：HDMI

【第9項 高階 4K】
• 影像感應器：1/2.5吋（含）以上 CMOS
• 顯示器：3.5吋（含）以上觸控彩色液晶
• 電子觀景窗
• 儲存：可抽換式記憶卡（每片至少64GB）/硬碟/Flash 合計 120GB（含）以上
• 影像紀錄：動態 3840×2160（含）以上，靜態 800萬畫素（含）以上
• 光學變焦：20倍（含）以上
• 數位變焦：200倍（含）以上
• 連接：HDMI + 3G-SDI
• 聲音輸入：XLR (3pin) 可外接麥克風
• 附屬功能：五軸防手震、ND濾光鏡、紅外線拍攝、機身附提把

六、共同規格：
• 影像壓縮：MPEG-2 TS / MPEG-4 AVCHD / AVC/H.264 / XF-AVC
• 影像輸出：1080p 高畫質
• 對焦模式：自動對焦（第9項另支援手動對焦）
• 手震補正功能
• 支援 Windows 11（含）以上

七、原廠附件：
• AC 電源充電器或充電線
• 編輯軟體
• 鋰電池兩組（連續使用1小時以上）或內建鋰電池（連續使用2小時以上）
• 影音傳輸線
• 中文使用手冊
• 攜行袋

(※ 履約條款請由左側「插入規格書」按鈕產生)"""
        },

    }

    @classmethod
    def get_all(cls) -> Dict:
        """取得所有範本"""
        return cls.TEMPLATES.copy()
    
    @classmethod
    def get_names(cls) -> List[str]:
        """取得所有範本名稱"""
        return list(cls.TEMPLATES.keys())
    
    @classmethod
    def get_by_name(cls, name: str) -> Optional[Dict]:
        """依名稱取得範本"""
        return cls.TEMPLATES.get(name)
