"""
投標廠商基本資格資料庫
========================
依據：常用投標廠商基本資格 V6.0 108/12/31

包含：
1. 工程採購資格
2. 財物採購資格
3. 勞務採購資格
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional


@dataclass
class VendorQualification:
    """廠商資格"""
    vendor_type: str  # 廠商設立登記類型
    capacity_limit: str  # 承攬造價限額或履約能力
    required_docs: List[str]  # 應繳證件
    legal_basis: List[str]  # 法令依據
    notes: str = ""  # 附註


@dataclass
class ProcurementCategory:
    """採購類別"""
    name: str  # 標的類別名稱
    category_type: str  # 工程/財物/勞務
    qualifications: List[VendorQualification]  # 廠商資格列表
    business_codes: List[str] = field(default_factory=list)  # 營業項目代碼


class VendorQualificationDatabase:
    """投標廠商基本資格資料庫"""
    
    # ==================== 工程採購資格 ====================
    ENGINEERING_QUALIFICATIONS = {
        "營繕工程": ProcurementCategory(
            name="營繕工程",
            category_type="工程",
            qualifications=[
                VendorQualification(
                    vendor_type="甲等綜合營造業",
                    capacity_limit="承攬造價限額：資本額十倍。工程規模：不受限制。",
                    required_docs=["承攬工程手冊", "綜合營造業登記證"],
                    legal_basis=[
                        "營造業法第4條、第7條暨施行細則第4條",
                        "營造業承攬工程造價限額工程規模範圍申報淨值及一定期間承攬總額認定辦法"
                    ],
                    notes="評鑑為第3級者，不予決標該廠商"
                ),
                VendorQualification(
                    vendor_type="乙等綜合營造業",
                    capacity_limit="承攬造價限額：9,000萬元（未依規定增資者為7,500萬元）",
                    required_docs=["承攬工程手冊", "綜合營造業登記證"],
                    legal_basis=["營造業法第4條、第7條"]
                ),
                VendorQualification(
                    vendor_type="丙等綜合營造業",
                    capacity_limit="承攬造價限額：2,700萬元（未依規定增資者為2,250萬元）",
                    required_docs=["承攬工程手冊", "綜合營造業登記證"],
                    legal_basis=["營造業法第4條、第7條"]
                ),
                VendorQualification(
                    vendor_type="土木包工業",
                    capacity_limit="承攬造價限額：720萬元（未依規定增資者為600萬元）",
                    required_docs=["承攬工程手冊", "土木包工業登記證"],
                    legal_basis=["營造業法第4條、第7條"]
                ),
                VendorQualification(
                    vendor_type="專業營造業",
                    capacity_limit="承攬造價限額：資本額十倍。工程規模：不受限制。",
                    required_docs=["承攬工程手冊", "專業營造業登記證"],
                    legal_basis=["營造業法第4條、第7條"]
                ),
            ]
        ),
        
        "建築物室內裝修工程": ProcurementCategory(
            name="建築物室內裝修工程",
            category_type="工程",
            qualifications=[
                VendorQualification(
                    vendor_type="營造業",
                    capacity_limit="同營繕工程",
                    required_docs=["同營繕工程"],
                    legal_basis=["同營繕工程"]
                ),
                VendorQualification(
                    vendor_type="室內裝修業（營業項目列有從事室內裝修施工之業務）",
                    capacity_limit="無",
                    required_docs=["室內裝修業登記證"],
                    legal_basis=["建築物室內裝修管理辦法第5條、第10條"]
                ),
            ]
        ),
        
        "裝潢工程": ProcurementCategory(
            name="裝潢工程",
            category_type="工程",
            qualifications=[
                VendorQualification(
                    vendor_type="營造業",
                    capacity_limit="同營繕工程",
                    required_docs=["同營繕工程"],
                    legal_basis=["同營繕工程"]
                ),
                VendorQualification(
                    vendor_type="室內裝修業（營業項目列有從事室內裝修施工之業務）",
                    capacity_limit="無",
                    required_docs=["室內裝修業登記證"],
                    legal_basis=["建築物室內裝修管理辦法第5條、第10條"]
                ),
                VendorQualification(
                    vendor_type="公司或行號（營業項目列有從事室內裝潢之業務）",
                    capacity_limit="從事建築物室內裝修管理辦法規定以外裝潢工程，如室內、櫥窗及展覽會場裝潢、壁紙張貼、高架地板安裝等",
                    required_docs=["公司登記證明文件或商業登記證明文件"],
                    legal_basis=["公司法或商業登記法"]
                ),
            ]
        ),
        
        "自來水管工程": ProcurementCategory(
            name="自來水管工程",
            category_type="工程",
            qualifications=[
                VendorQualification(
                    vendor_type="甲等自來水管承裝商",
                    capacity_limit="承攬裝修自來水導水、送水、配水管線及自來水用戶用水設備工程業務",
                    required_docs=["自來水管承裝商營業許可證書", "承辦工程手冊"],
                    legal_basis=["自來水管承裝商管理辦法"]
                ),
                VendorQualification(
                    vendor_type="乙等自來水管承裝商",
                    capacity_limit="得承辦新臺幣一百萬元以下之自來水用戶用水設備工程",
                    required_docs=["自來水管承裝商營業許可證書", "承辦工程手冊"],
                    legal_basis=["自來水管承裝商管理辦法"]
                ),
                VendorQualification(
                    vendor_type="丙等自來水管承裝商",
                    capacity_limit="得承辦新臺幣五十萬元以下之自來水用戶用水設備工程",
                    required_docs=["自來水管承裝商營業許可證書", "承辦工程手冊"],
                    legal_basis=["自來水管承裝商管理辦法"]
                ),
            ]
        ),
        
        "電器承裝工程": ProcurementCategory(
            name="電器承裝工程",
            category_type="工程",
            qualifications=[
                VendorQualification(
                    vendor_type="甲專級承裝業",
                    capacity_limit="承裝電壓二萬五千伏特以下之電業配電外線工程，且其配電外線工程金額在新臺幣一億元以上",
                    required_docs=["電器承裝業登記證"],
                    legal_basis=["電器承裝業管理規則第3條、第4條"]
                ),
                VendorQualification(
                    vendor_type="甲級承裝業",
                    capacity_limit="電業供電設備及用戶用電設備裝設維修工程",
                    required_docs=["電器承裝業登記證"],
                    legal_basis=["電器承裝業管理規則第3條、第4條"]
                ),
                VendorQualification(
                    vendor_type="乙級承裝業",
                    capacity_limit="電業低壓供電設備及用戶低壓用電設備裝設維修工程",
                    required_docs=["電器承裝業登記證"],
                    legal_basis=["電器承裝業管理規則第3條、第4條"]
                ),
                VendorQualification(
                    vendor_type="丙級承裝業",
                    capacity_limit="承裝低壓電燈用戶用電設備裝設維修工程",
                    required_docs=["電器承裝業登記證"],
                    legal_basis=["電器承裝業管理規則第3條、第4條"]
                ),
            ]
        ),
        
        "冷凍空調工程": ProcurementCategory(
            name="冷凍空調工程",
            category_type="工程",
            qualifications=[
                VendorQualification(
                    vendor_type="特等冷凍空調業",
                    capacity_limit="一次製造或安裝一千噸以上空調或五百馬力以上冷凍工程之經歷或能力",
                    required_docs=["冷凍空調業登記證"],
                    legal_basis=["冷凍空調業管理條例第5條、第9條"]
                ),
                VendorQualification(
                    vendor_type="甲等冷凍空調業",
                    capacity_limit="一次製造或安裝五百噸以上未滿一千噸之空調或二百馬力以上未滿五百馬力冷凍工程之經歷或能力",
                    required_docs=["冷凍空調業登記證"],
                    legal_basis=["冷凍空調業管理條例第5條、第9條"]
                ),
                VendorQualification(
                    vendor_type="乙等冷凍空調業",
                    capacity_limit="一次製造或安裝一百噸以上未滿五百噸之空調或五十馬力以上未滿兩百馬力冷凍工程之經歷或能力",
                    required_docs=["冷凍空調業登記證"],
                    legal_basis=["冷凍空調業管理條例第5條、第9條"]
                ),
                VendorQualification(
                    vendor_type="丙等冷凍空調業",
                    capacity_limit="一次製造或安裝一百噸以下空調或五十馬力以下冷凍工程之經歷或能力",
                    required_docs=["冷凍空調業登記證"],
                    legal_basis=["冷凍空調業管理條例第5條、第9條"]
                ),
            ]
        ),
        
        "消防設備安裝工程": ProcurementCategory(
            name="消防設備安裝工程",
            category_type="工程",
            qualifications=[
                VendorQualification(
                    vendor_type="消防安全設備安裝工程業",
                    capacity_limit="依各類場所消防安全設備設置標準規定，經營消防設備安裝工程之施工、維護業務",
                    required_docs=[
                        "消防設備師、消防設備士證書或消防安全設備設計監造或裝置檢修暫行執業證書",
                        "公司登記證明文件或商業登記證明文件"
                    ],
                    legal_basis=["消防法第7條"]
                ),
            ]
        ),
    }
    
    # ==================== 財物採購資格 ====================
    GOODS_QUALIFICATIONS = {
        "西藥": ProcurementCategory(
            name="西藥",
            category_type="財物",
            business_codes=["西藥製造業", "西藥批發業", "西藥零售業"],
            qualifications=[
                VendorQualification(
                    vendor_type="其營業項目列有「西藥製造業」、「西藥批發業」、「西藥零售業」者",
                    capacity_limit="無",
                    required_docs=["藥商許可執照"],
                    legal_basis=["藥事法第14條及第27條", "藥事法施行細則第10條"]
                ),
            ]
        ),
        
        "中藥": ProcurementCategory(
            name="中藥",
            category_type="財物",
            business_codes=["中藥製造業", "中藥批發業", "中藥零售業"],
            qualifications=[
                VendorQualification(
                    vendor_type="其營業項目列有「中藥製造業」、「中藥批發業」、「中藥零售業」者",
                    capacity_limit="無",
                    required_docs=["藥商許可執照"],
                    legal_basis=["藥事法第14條、第27條及第64條", "藥事法施行細則第10條"]
                ),
            ]
        ),
        
        "醫療器材": ProcurementCategory(
            name="醫療器材",
            category_type="財物",
            business_codes=["醫療器材製造業", "醫療器材批發業", "醫療器材零售業"],
            qualifications=[
                VendorQualification(
                    vendor_type="其營業項目列有「醫療器材製造業」、「醫療器材批發業」、「醫療器材零售業」者",
                    capacity_limit="無",
                    required_docs=["藥商許可執照"],
                    legal_basis=["藥事法第14條、第27條、第40條", "藥事法施行細則第10條"]
                ),
            ]
        ),
        
        "電腦及週邊設備": ProcurementCategory(
            name="電腦及週邊設備",
            category_type="財物",
            business_codes=["資料儲存及處理設備製造業", "事務性機器設備批發業", "電腦及事務性機器設備零售業"],
            qualifications=[
                VendorQualification(
                    vendor_type="其營業項目列有「資料儲存及處理設備製造業」、「事務性機器設備批發業」、「電腦及事務性機器設備零售業」或得以製造、販售電腦、週邊設備之業務者",
                    capacity_limit="無",
                    required_docs=["合法登記或設立之證明文件"],
                    legal_basis=["公司法或商業登記法"]
                ),
            ]
        ),
        
        "紙產品": ProcurementCategory(
            name="紙產品",
            category_type="財物",
            business_codes=["紙漿製造業", "紙製造業", "紙容器製造業", "加工紙製造業", "家庭及衛生用紙製造業", "其他紙製品製造業"],
            qualifications=[
                VendorQualification(
                    vendor_type="其營業項目列有相關紙製品製造或販售業務者",
                    capacity_limit="無",
                    required_docs=["合法登記或設立之證明文件"],
                    legal_basis=["公司法或商業登記法"]
                ),
            ]
        ),
        
        "體育用品": ProcurementCategory(
            name="體育用品",
            category_type="財物",
            business_codes=["體育用品製造業", "運動器材批發業", "文教、樂器、育樂用品零售業"],
            qualifications=[
                VendorQualification(
                    vendor_type="其營業項目列有「體育用品製造業」、「運動器材批發業」、「文教、樂器、育樂用品零售業」或得以製造、販售體育用品之業務者",
                    capacity_limit="無",
                    required_docs=["合法登記或設立之證明文件"],
                    legal_basis=["公司法或商業登記法"]
                ),
            ]
        ),
        
        "家電": ProcurementCategory(
            name="家電（包括冷氣機、除濕機、視聽電子產品等）",
            category_type="財物",
            business_codes=["家用電器製造業", "電器批發業", "電器零售業"],
            qualifications=[
                VendorQualification(
                    vendor_type="其營業項目列有「家用電器製造業」、「電器批發業」、「電器零售業」或得以製造、販售電器之業務者",
                    capacity_limit="無",
                    required_docs=["合法登記或設立之證明文件"],
                    legal_basis=["公司法或商業登記法"]
                ),
            ]
        ),
        
        "服裝": ProcurementCategory(
            name="服裝",
            category_type="財物",
            business_codes=["成衣業", "布疋、衣著、鞋、帽、傘、服飾品批發業", "布疋、衣著、鞋、帽、傘、服飾品零售業", "百貨公司業"],
            qualifications=[
                VendorQualification(
                    vendor_type="其營業項目列有「成衣業」、「布疋、衣著、鞋、帽、傘、服飾品批發業」、「布疋、衣著、鞋、帽、傘、服飾品零售業」、「百貨公司業」或得以製造、販售服裝之業務者",
                    capacity_limit="無",
                    required_docs=["合法登記或設立之證明文件"],
                    legal_basis=["公司法或商業登記法"]
                ),
            ]
        ),
        
        "小客車租賃（不含駕駛）": ProcurementCategory(
            name="小客車租賃（不含駕駛）",
            category_type="財物",
            qualifications=[
                VendorQualification(
                    vendor_type="甲種小客車租賃業、乙種小客車租賃業",
                    capacity_limit="無",
                    required_docs=["汽車運輸業營業執照"],
                    legal_basis=["公路法第34條", "汽車運輸業管理規則"]
                ),
            ]
        ),
    }
    
    # ==================== 勞務採購資格 ====================
    SERVICE_QUALIFICATIONS = {
        "建築物工程之技術服務": ProcurementCategory(
            name="建築物工程之技術服務",
            category_type="勞務",
            qualifications=[
                VendorQualification(
                    vendor_type="建築師事務所",
                    capacity_limit="無",
                    required_docs=["開業證書", "建築師公會會員證"],
                    legal_basis=["建築師法第16條及第28條"]
                ),
            ]
        ),
        
        "建築物結構補強工程之技術服務": ProcurementCategory(
            name="建築物結構補強工程之技術服務",
            category_type="勞務",
            qualifications=[
                VendorQualification(
                    vendor_type="建築師事務所",
                    capacity_limit="無",
                    required_docs=["開業證書", "建築師公會會員證"],
                    legal_basis=["建築師法第16條、第28條"]
                ),
                VendorQualification(
                    vendor_type="工程技術顧問業",
                    capacity_limit="土木工程科限建築物高度36公尺以下",
                    required_docs=[
                        "工程技術顧問公司登記證（科別：結構工程科、土木工程科）",
                        "技師執業執照",
                        "中華民國工程技術顧問商業同業公會或地方同業公會之會員證"
                    ],
                    legal_basis=["技師法第8條", "工程技術顧問公司管理條例第8條", "各科技師執業範圍"]
                ),
                VendorQualification(
                    vendor_type="專業技師事務所",
                    capacity_limit="土木工程科限建築物高度36公尺以下",
                    required_docs=["技師執業執照（科別：結構工程科、土木工程科）", "技師公會會員證"],
                    legal_basis=["技師法第8條"]
                ),
            ]
        ),
        
        "公共工程之技術服務": ProcurementCategory(
            name="公共工程之技術服務",
            category_type="勞務",
            qualifications=[
                VendorQualification(
                    vendor_type="工程技術顧問業",
                    capacity_limit="無",
                    required_docs=[
                        "工程技術顧問公司登記證",
                        "技師執業執照",
                        "中華民國工程技術顧問商業同業公會或地方同業公會之會員證"
                    ],
                    legal_basis=["技師法第8條", "工程技術顧問公司管理條例", "各科技師執業範圍"]
                ),
                VendorQualification(
                    vendor_type="專業技師事務所",
                    capacity_limit="無",
                    required_docs=["技師執業執照", "技師公會會員證"],
                    legal_basis=["技師法第8條"]
                ),
            ]
        ),
        
        "不動產估價業務": ProcurementCategory(
            name="不動產估價業務",
            category_type="勞務",
            qualifications=[
                VendorQualification(
                    vendor_type="不動產估價師事務所",
                    capacity_limit="無",
                    required_docs=["開業執照"],
                    legal_basis=["不動產估價師法第14條"]
                ),
                VendorQualification(
                    vendor_type="建築師事務所（僅限建築物估價業務）",
                    capacity_limit="僅限建築物估價業務",
                    required_docs=["開業證書", "建築師公會會員證"],
                    legal_basis=["不動產估價師法第14條"]
                ),
            ]
        ),
        
        "保全服務": ProcurementCategory(
            name="保全服務",
            category_type="勞務",
            qualifications=[
                VendorQualification(
                    vendor_type="保全業",
                    capacity_limit="無",
                    required_docs=["公司登記證明文件或商業登記證明文件"],
                    legal_basis=["保全業法第3條"]
                ),
            ]
        ),
        
        "廢棄物清除": ProcurementCategory(
            name="廢棄物清除",
            category_type="勞務",
            business_codes=["J101030", "J101090"],
            qualifications=[
                VendorQualification(
                    vendor_type="甲級廢棄物清除業",
                    capacity_limit="從事一般廢棄物、一般事業廢棄物及有害事業廢棄物清除業務",
                    required_docs=["廢棄物清除許可證"],
                    legal_basis=["廢棄物清理法", "公民營廢棄物清除處理機構許可管理辦法第3條及第6條"]
                ),
                VendorQualification(
                    vendor_type="乙級廢棄物清除業",
                    capacity_limit="從事一般廢棄物及一般事業廢棄物清除業務",
                    required_docs=["廢棄物清除許可證"],
                    legal_basis=["廢棄物清理法", "公民營廢棄物清除處理機構許可管理辦法第3條及第6條"]
                ),
                VendorQualification(
                    vendor_type="丙級廢棄物清除業",
                    capacity_limit="從事每月總計九百公噸以下一般廢棄物及一般事業廢棄物清除業務",
                    required_docs=["廢棄物清除許可證"],
                    legal_basis=["廢棄物清理法", "公民營廢棄物清除處理機構許可管理辦法第3條及第6條"]
                ),
            ]
        ),
        
        "廢棄物處理": ProcurementCategory(
            name="廢棄物處理",
            category_type="勞務",
            business_codes=["J101040", "J101090"],
            qualifications=[
                VendorQualification(
                    vendor_type="甲級廢棄物處理業",
                    capacity_limit="從事一般廢棄物、一般事業廢棄物及有害事業廢棄物處理業務",
                    required_docs=["廢棄物處理許可證"],
                    legal_basis=["廢棄物清理法"]
                ),
                VendorQualification(
                    vendor_type="乙級廢棄物處理業",
                    capacity_limit="從事一般廢棄物及一般事業廢棄物處理業務",
                    required_docs=["廢棄物處理許可證"],
                    legal_basis=["廢棄物清理法"]
                ),
            ]
        ),
        
        "國外旅行服務": ProcurementCategory(
            name="國外旅行服務",
            category_type="勞務",
            qualifications=[
                VendorQualification(
                    vendor_type="綜合旅行業",
                    capacity_limit="無",
                    required_docs=["旅行業執照"],
                    legal_basis=["旅行業管理規則第3條"]
                ),
                VendorQualification(
                    vendor_type="甲種旅行業",
                    capacity_limit="無",
                    required_docs=["旅行業執照"],
                    legal_basis=["旅行業管理規則第3條"]
                ),
            ]
        ),
        
        "國內旅行服務": ProcurementCategory(
            name="國內旅行服務",
            category_type="勞務",
            qualifications=[
                VendorQualification(
                    vendor_type="綜合旅行業",
                    capacity_limit="無",
                    required_docs=["旅行業執照"],
                    legal_basis=["旅行業管理規則第3條"]
                ),
                VendorQualification(
                    vendor_type="甲種旅行業",
                    capacity_limit="無",
                    required_docs=["旅行業執照"],
                    legal_basis=["旅行業管理規則第3條"]
                ),
                VendorQualification(
                    vendor_type="乙種旅行業",
                    capacity_limit="無",
                    required_docs=["旅行業執照"],
                    legal_basis=["旅行業管理規則第3條"]
                ),
            ]
        ),
        
        "小客車租賃（含駕駛）": ProcurementCategory(
            name="小客車租賃（含駕駛）",
            category_type="勞務",
            qualifications=[
                VendorQualification(
                    vendor_type="甲種小客車租賃業、乙種小客車租賃業",
                    capacity_limit="無",
                    required_docs=["汽車運輸業營業執照"],
                    legal_basis=["公路法第34條", "汽車運輸業管理規則"]
                ),
            ]
        ),
        
        "租用遊覽車、客運": ProcurementCategory(
            name="租用遊覽車、客運",
            category_type="勞務",
            qualifications=[
                VendorQualification(
                    vendor_type="遊覽車客運業者",
                    capacity_limit="無",
                    required_docs=["汽車運輸業營業執照"],
                    legal_basis=["公路法第34條", "汽車運輸業管理規則"]
                ),
                VendorQualification(
                    vendor_type="公路汽車客運業",
                    capacity_limit="無",
                    required_docs=["汽車運輸業營業執照"],
                    legal_basis=["公路法第34條", "汽車運輸業管理規則"]
                ),
                VendorQualification(
                    vendor_type="市區汽車客運業",
                    capacity_limit="無",
                    required_docs=["汽車運輸業營業執照"],
                    legal_basis=["公路法第34條", "汽車運輸業管理規則"]
                ),
            ]
        ),
        
        "消防設備之檢修": ProcurementCategory(
            name="消防設備之檢修",
            category_type="勞務",
            qualifications=[
                VendorQualification(
                    vendor_type="消防安全設備安裝工程業",
                    capacity_limit="無",
                    required_docs=["檢修機構合格證書"],
                    legal_basis=["消防法第7條", "消防安全設備檢修專業機構管理辦法"]
                ),
                VendorQualification(
                    vendor_type="消防安全設備檢修業",
                    capacity_limit="無",
                    required_docs=["檢修機構合格證書"],
                    legal_basis=["消防法第7條", "消防安全設備檢修專業機構管理辦法"]
                ),
            ]
        ),
        
        "室內裝修之設計業務": ProcurementCategory(
            name="室內裝修之設計業務",
            category_type="勞務",
            qualifications=[
                VendorQualification(
                    vendor_type="建築師事務所",
                    capacity_limit="無",
                    required_docs=["開業證書", "建築師公會會員證"],
                    legal_basis=["建築物室內裝修管理辦法第5條"]
                ),
                VendorQualification(
                    vendor_type="室內裝修業（營業項目列有得從事室內裝修設計之業務）",
                    capacity_limit="無",
                    required_docs=["室內裝修業登記證"],
                    legal_basis=["建築物室內裝修管理辦法第5條"]
                ),
            ]
        ),
        
        "職工一般健康檢查": ProcurementCategory(
            name="職工一般健康檢查",
            category_type="勞務",
            qualifications=[
                VendorQualification(
                    vendor_type="經地方衛生主管機關核准登記之醫療機構",
                    capacity_limit="無",
                    required_docs=["開業執照"],
                    legal_basis=["醫療法第15條"]
                ),
                VendorQualification(
                    vendor_type="中央衛生主管機關評鑑為合格之醫院",
                    capacity_limit="無",
                    required_docs=["開業執照", "中央衛生主管機關評鑑合格證明書"],
                    legal_basis=["醫療法第15條", "辦理勞工體格與健康檢查醫療機構認可及管理辦法"]
                ),
                VendorQualification(
                    vendor_type="勞動部認可辦理勞工體格與健康檢查之醫療機構",
                    capacity_limit="無",
                    required_docs=["開業執照", "勞動部認可辦理勞工體格與健康檢查之醫療機構核准函"],
                    legal_basis=["醫療法第15條", "辦理勞工體格與健康檢查醫療機構認可及管理辦法"]
                ),
            ]
        ),
        
        "清潔服務": ProcurementCategory(
            name="清潔服務",
            category_type="勞務",
            business_codes=["建築物清潔服務業", "其他環境衛生及污染防治服務業", "公寓大廈管理服務業"],
            qualifications=[
                VendorQualification(
                    vendor_type="非屬營利事業之法人、機構或團體（章程任務內容應與清潔服務之業務相關者）",
                    capacity_limit="無",
                    required_docs=["依法核准設立之登記證明文件", "章程"],
                    legal_basis=["相關設立法規"]
                ),
                VendorQualification(
                    vendor_type="屬營利事業之公司或行號（營業項目列有「建築物清潔服務業」、「其他環境衛生及污染防治服務業」、「公寓大廈管理服務業」或得以提供清潔服務之業務者）",
                    capacity_limit="無",
                    required_docs=["合法登記或設立之證明文件"],
                    legal_basis=["公司法或商業登記法"]
                ),
            ]
        ),
        
        "資訊服務": ProcurementCategory(
            name="資訊服務",
            category_type="勞務",
            business_codes=["資訊軟體服務業", "資料處理服務業", "電子資訊供應服務業", "第三方支付服務業"],
            qualifications=[
                VendorQualification(
                    vendor_type="非屬營利事業之法人、機構或團體（章程任務內容應與資訊服務之業務相關者）",
                    capacity_limit="無",
                    required_docs=["依法核准設立之登記證明文件", "章程"],
                    legal_basis=["相關設立法規"]
                ),
                VendorQualification(
                    vendor_type="屬營利事業之公司或行號（營業項目列有「資訊軟體服務業」、「資料處理服務業」、「電子資訊供應服務業」或「第三方支付服務業」或得以承辦資訊服務之相關業務者）",
                    capacity_limit="無",
                    required_docs=["合法登記或設立之證明文件"],
                    legal_basis=["公司法或商業登記法"]
                ),
            ]
        ),
    }
    
    @classmethod
    def get_all_categories(cls) -> Dict[str, Dict[str, ProcurementCategory]]:
        """取得所有採購類別"""
        return {
            "工程採購": cls.ENGINEERING_QUALIFICATIONS,
            "財物採購": cls.GOODS_QUALIFICATIONS,
            "勞務採購": cls.SERVICE_QUALIFICATIONS,
        }
    
    @classmethod
    def get_category(cls, category_name: str) -> Optional[ProcurementCategory]:
        """根據類別名稱取得採購類別資料"""
        all_cats = {
            **cls.ENGINEERING_QUALIFICATIONS,
            **cls.GOODS_QUALIFICATIONS,
            **cls.SERVICE_QUALIFICATIONS,
        }
        return all_cats.get(category_name)
    
    @classmethod
    def get_qualification_text(cls, category_name: str) -> str:
        """取得廠商資格的文字說明（用於規格書）"""
        category = cls.get_category(category_name)
        if not category:
            return ""
        
        lines = [f"【{category.name}】投標廠商基本資格：\n"]
        
        for i, qual in enumerate(category.qualifications, 1):
            lines.append(f"{i}. {qual.vendor_type}")
            if qual.capacity_limit and qual.capacity_limit != "無":
                lines.append(f"   承攬能力：{qual.capacity_limit}")
            lines.append(f"   應繳證件：{', '.join(qual.required_docs)}")
            lines.append(f"   法令依據：{', '.join(qual.legal_basis)}")
            if qual.notes:
                lines.append(f"   附註：{qual.notes}")
            lines.append("")
        
        return "\n".join(lines)
    
    @classmethod
    def get_required_docs_list(cls, category_name: str) -> List[str]:
        """取得應繳證件清單"""
        category = cls.get_category(category_name)
        if not category:
            return []
        
        docs = set()
        for qual in category.qualifications:
            docs.update(qual.required_docs)
        return list(docs)
    
    @classmethod
    def get_legal_basis_list(cls, category_name: str) -> List[str]:
        """取得法令依據清單"""
        category = cls.get_category(category_name)
        if not category:
            return []
        
        basis = set()
        for qual in category.qualifications:
            basis.update(qual.legal_basis)
        return list(basis)
    
    @classmethod
    def search_by_keyword(cls, keyword: str) -> List[ProcurementCategory]:
        """根據關鍵字搜尋採購類別"""
        results = []
        all_cats = {
            **cls.ENGINEERING_QUALIFICATIONS,
            **cls.GOODS_QUALIFICATIONS,
            **cls.SERVICE_QUALIFICATIONS,
        }
        
        for name, cat in all_cats.items():
            if keyword in name:
                results.append(cat)
            elif any(keyword in code for code in cat.business_codes):
                results.append(cat)
            elif any(keyword in qual.vendor_type for qual in cat.qualifications):
                results.append(cat)
        
        return results


# 便利函式
def get_vendor_qualification(category_name: str) -> str:
    """取得廠商資格文字說明"""
    return VendorQualificationDatabase.get_qualification_text(category_name)


def get_required_documents(category_name: str) -> List[str]:
    """取得應繳證件"""
    return VendorQualificationDatabase.get_required_docs_list(category_name)


# 採購類別與系統分類的對照表
CATEGORY_MAPPING = {
    # 系統選項 -> 廠商資格資料庫類別
    "📦 一般財物": None,  # 一般財物無特殊資格要求
    "💻 電腦及週邊設備": "電腦及週邊設備",
    "🏗️ 營繕工程": "營繕工程",
    "🔧 室內裝修工程": "建築物室內裝修工程",
    "❄️ 冷凍空調工程": "冷凍空調工程",
    "⚡ 電器承裝工程": "電器承裝工程",
    "🚿 自來水管工程": "自來水管工程",
    "🔥 消防設備工程": "消防設備安裝工程",
    "🧹 清潔服務": "清潔服務",
    "🛡️ 保全服務": "保全服務",
    "🚐 遊覽車/客運租用": "租用遊覽車、客運",
    "🚗 小客車租賃": "小客車租賃（含駕駛）",
    "🗑️ 廢棄物清除處理": "廢棄物清除",
    "✈️ 旅行服務": "國內旅行服務",
    "💊 醫療器材/藥品": "醫療器材",
    "💉 健康檢查": "職工一般健康檢查",
    "🖥️ 資訊服務": "資訊服務",
    "📐 建築技術服務": "建築物工程之技術服務",
}


def get_qualification_for_category(ui_category: str) -> Optional[str]:
    """根據 UI 選項取得廠商資格說明"""
    db_category = CATEGORY_MAPPING.get(ui_category)
    if db_category:
        return VendorQualificationDatabase.get_qualification_text(db_category)
    return None


# 測試
if __name__ == "__main__":
    print("=== 投標廠商基本資格資料庫測試 ===\n")
    
    # 測試取得營繕工程資格
    print(get_vendor_qualification("營繕工程"))
    
    # 測試取得清潔服務資格
    print(get_vendor_qualification("清潔服務"))
    
    # 測試搜尋
    results = VendorQualificationDatabase.search_by_keyword("消防")
    print(f"搜尋「消防」找到 {len(results)} 個類別")
    for r in results:
        print(f"  - {r.name}")
