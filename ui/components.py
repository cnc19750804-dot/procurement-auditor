"""
UI 元件模組
===========
Streamlit 界面元件
"""

import streamlit as st
from typing import List, Optional
from dataclasses import dataclass, field

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.data_models import Issue, AuditResult, CaseInfo


@dataclass
class AppState:
    """應用程式狀態管理"""
    spec_content: str = ""
    analyzed: bool = False
    result: Optional[AuditResult] = None
    highlighted_html: str = ""
    optimized_text: str = ""
    modifications: List[str] = field(default_factory=list)
    last_uploaded_file: Optional[str] = None
    
    def reset(self):
        """重置所有狀態"""
        self.spec_content = ""
        self.analyzed = False
        self.result = None
        self.highlighted_html = ""
        self.optimized_text = ""
        self.modifications = []
        self.last_uploaded_file = None


def get_app_state() -> AppState:
    """取得或初始化應用程式狀態"""
    if "app_state" not in st.session_state:
        st.session_state.app_state = AppState()
    return st.session_state.app_state


def get_case_info_from_sidebar() -> CaseInfo:
    """從側邊欄取得採購案資訊"""
    return CaseInfo(
        case_number=st.session_state.get("case_number", ""),
        case_name=st.session_state.get("case_name", ""),
        department=st.session_state.get("department", ""),
        contact_phone=st.session_state.get("contact_phone", ""),
        delivery_days=st.session_state.get("delivery_days", "30"),
        warranty_years=st.session_state.get("warranty_years", "1")
    )


def render_sidebar_params() -> tuple:
    """渲染側邊欄參數設定，回傳 (budget, custom_keywords, funding_source)"""
    st.header("⚙️ 審查參數")
    
    # 經費來源選擇
    funding_source = st.selectbox(
        "💰 經費來源",
        options=["校內款", "政府補助款", "補助款+配合款"],
        index=0,
        help="不同經費來源適用不同採購法規"
    )
    
    budget = st.number_input(
        "預算金額 (NT$)",
        min_value=0,
        value=1000000,
        step=10000,
        format="%d",
        help="影響風險等級判定及採購方式"
    )
    
    # 根據經費來源顯示不同的採購門檻
    if funding_source == "校內款":
        # 康寧大學採購金額門檻 (依 112 年採購驗收辦法第6條)
        st.caption("📌 **本校採購門檻 (112年版)**")
        if budget < 150000:
            st.success("議比價 (未達15萬)｜1~2家估價")
        elif budget < 1500000:
            st.warning("公開徵求/招標 (15萬~150萬)｜總務長核定底價")
        elif budget < 5000000:
            st.error("公開招標 (150萬~500萬)｜校長核定底價")
        else:
            st.error("🔴 公開招標 (500萬↑)｜**採購小組審議**")
    
    elif funding_source == "政府補助款":
        # 政府採購法門檻
        st.caption("📌 **政府採購法門檻**")
        if budget < 100000:
            st.info("小額採購 (未達10萬)｜逕洽廠商")
        elif budget < 1500000:
            st.success("限制性招標/公開取得 (10萬~150萬)")
        elif budget < 10000000:
            st.warning("公開招標 (150萬~1000萬)｜需刊登採購公報")
        else:
            st.error("🔴 巨額採購 (1000萬↑)｜需上網公告")
        st.info("⚠️ 補助款採購須依政府採購法辦理")
    
    else:  # 補助款+配合款
        st.caption("📌 **混合經費採購**")
        st.warning("⚠️ 補助款+配合款通常**從嚴適用政府採購法**")
        if budget < 100000:
            st.info("小額採購 (未達10萬)")
        elif budget < 1500000:
            st.success("限制性招標/公開取得 (10萬~150萬)")
        else:
            st.error("公開招標 (150萬↑)｜需刊登採購公報")
    
    st.divider()
    
    # 採購案資訊
    st.subheader("📋 採購案資訊")
    st.text_input("採購案號", placeholder="例：114329", help="格式：年度+流水號", key="case_number")
    st.text_input("採購名稱", placeholder="例：電腦設備採購案", key="case_name")
    st.text_input("請購單位", placeholder="例：資訊中心", key="department")
    st.text_input("校內分機號碼", placeholder="例：500", key="contact_phone")
    
    col_a, col_b = st.columns(2)
    with col_a:
        st.text_input("交貨天數", value="30", key="delivery_days")
    with col_b:
        st.text_input("保固年數", value="1", key="warranty_years")
    
    # 產生履約條款區塊
    st.caption("📝 **履約條款產生器**")
    col_btn1, col_btn2 = st.columns(2)
    
    delivery = st.session_state.get("delivery_days", "30")
    warranty = st.session_state.get("warranty_years", "1")
    
    clause_text = f"""【履約條款】
一、履約期限：決標日（或本校通知日）次日起 {delivery} 日曆天內完成交貨安裝測試。
二、保固期限：自全部完成履約並經驗收合格之次日起 {warranty} 年。
三、交貨地點：本校指定地點。
四、付款條件：驗收合格後一次付清。
五、逾期罰則：每逾期1日，按契約價金千分之一計罰違約金。
六、不得使用大陸廠牌資通訊產品。"""
    
    with col_btn1:
        if st.button("📋 產生條款", help="產生標準履約條款供複製"):
            st.session_state["generated_clause"] = clause_text
            st.toast("✅ 已產生條款！")
    
    with col_btn2:
        if st.button("📥 插入規格書", help="將條款插入到規格書（會替換提示文字）"):
            if "app_state" in st.session_state:
                import re
                current_content = st.session_state.app_state.spec_content or ""
                
                # 檢查是否有提示文字需要替換
                placeholder_pattern = r'\(※.*?插入規格書.*?\)'
                if re.search(placeholder_pattern, current_content):
                    # 替換提示文字為履約條款
                    new_content = re.sub(placeholder_pattern, '', current_content, count=1)
                    new_content = new_content.rstrip() + "\n\n" + clause_text
                else:
                    # 檢查是否已有履約條款
                    if "【履約條款】" in current_content:
                        # 替換舊的履約條款
                        new_content = re.sub(
                            r'【履約條款】.*?(?=\n\n|\Z)', 
                            clause_text, 
                            current_content, 
                            flags=re.DOTALL
                        )
                        st.toast("✅ 已更新履約條款！")
                    else:
                        # 直接附加在末尾
                        new_content = current_content.rstrip() + "\n\n" + clause_text
                        st.toast("✅ 已插入規格書！")
                
                st.session_state.app_state.spec_content = new_content
                st.session_state.app_state.analyzed = False
                st.rerun()
    
    # 顯示產生的條款
    if "generated_clause" in st.session_state:
        st.code(st.session_state["generated_clause"], language=None)
    
    st.divider()
    
    # 採購類別選擇 (用於廠商資格提示和契約書產生)
    st.subheader("🏢 採購類別設定")
    procurement_category = st.selectbox(
        "採購類別",
        options=[
            "-- 請選擇 --",
            "📦 一般財物",
            "💻 電腦及週邊設備",
            "🏗️ 營繕工程",
            "🔧 室內裝修工程",
            "❄️ 冷凍空調工程",
            "⚡ 電器承裝工程",
            "🚿 自來水管工程",
            "🔥 消防設備工程",
            "🧹 清潔服務",
            "🛡️ 保全服務",
            "🚐 遊覽車/客運租用",
            "🚗 小客車租賃",
            "🗑️ 廢棄物清除處理",
            "✈️ 旅行服務",
            "💊 醫療器材/藥品",
            "💉 健康檢查",
            "🖥️ 資訊服務",
            "📐 建築技術服務",
        ],
        key="procurement_category"
    )
    
    # 顯示對應的廠商資格要求
    _show_vendor_qualification(procurement_category)
    
    # 契約書產生按鈕
    st.divider()
    st.subheader("📄 契約書產生")
    
    # 類別對應表
    category_mapping = {
        "📦 一般財物": "財物",
        "💻 電腦及週邊設備": "財物",
        "🏗️ 營繕工程": "工程",
        "🔧 室內裝修工程": "工程",
        "❄️ 冷凍空調工程": "工程",
        "⚡ 電器承裝工程": "工程",
        "🚿 自來水管工程": "工程",
        "🔥 消防設備工程": "工程",
        "🧹 清潔服務": "勞務",
        "🛡️ 保全服務": "勞務",
        "🚐 遊覽車/客運租用": "勞務",
        "🚗 小客車租賃": "勞務",
        "🗑️ 廢棄物清除處理": "勞務",
        "✈️ 旅行服務": "勞務",
        "💊 醫療器材/藥品": "財物",
        "💉 健康檢查": "勞務",
        "🖥️ 資訊服務": "資訊",
        "📐 建築技術服務": "勞務",
    }
    
    if procurement_category != "-- 請選擇 --":
        contract_type = category_mapping.get(procurement_category, "財物")
        st.caption(f"📋 將產生「{contract_type}採購契約書」")
        
        col_contract, col_requisition = st.columns(2)
        
        with col_contract:
            if st.button("📄 產生契約書", type="secondary", help="根據採購資訊和規格書內容產生契約書"):
                from generators.contract_generator import ContractGenerator
                
                # 收集採購資訊
                case_info = {
                    "case_name": st.session_state.get("case_name", "○○採購案"),
                    "budget": budget,
                    "delivery_days": st.session_state.get("delivery_days", "30"),
                    "warranty_years": st.session_state.get("warranty_years", "1"),
                }
                
                # 取得規格書內容
                spec_content = ""
                if "app_state" in st.session_state:
                    spec_content = st.session_state.app_state.spec_content or ""
                
                # 產生契約書
                contract_text = ContractGenerator.generate(
                    category=contract_type,
                    case_info=case_info,
                    spec_content=spec_content,
                    funding_source=funding_source
                )
                
                st.session_state["generated_contract"] = contract_text
                st.session_state["contract_type"] = contract_type
                st.toast(f"✅ 已產生 {contract_type}採購契約書！")
        
        with col_requisition:
            if st.button("📋 填寫說明單", type="secondary", help="前往填寫15萬元以上請購案申請單位說明單"):
                # 將規格書審查頁面的資料同步到請購說明單頁面
                st.session_state["req_case_number"] = st.session_state.get("case_number", "")
                st.session_state["req_case_name"] = st.session_state.get("case_name", "")
                st.session_state["req_delivery_days"] = int(st.session_state.get("delivery_days", 30))
                st.session_state["req_warranty_years_custom"] = int(st.session_state.get("warranty_years", 1))
                st.session_state["req_budget"] = budget
                
                # 根據保固年數設定選項
                warranty_years = int(st.session_state.get("warranty_years", 1))
                if warranty_years == 1:
                    st.session_state["req_warranty_option"] = "保固1年"
                elif warranty_years == 2:
                    st.session_state["req_warranty_option"] = "保固2年"
                elif warranty_years == 3:
                    st.session_state["req_warranty_option"] = "保固3年"
                else:
                    st.session_state["req_warranty_option"] = "其他（自訂）"
                
                # 根據預算設定履約保證金
                if budget >= 1500000:
                    st.session_state["req_need_performance_bond"] = "需繳納"
                    st.session_state["req_performance_bond_percent"] = 10
                else:
                    st.session_state["req_need_performance_bond"] = "無需繳納"
                    st.session_state["req_no_bond_reason"] = "未達公告金額之工程、財物採購"
                
                # 切換到請購說明單頁面
                st.session_state["page_selector"] = "📋 請購說明單"
                st.toast("💡 已帶入採購資訊，請繼續填寫說明單！")
                st.rerun()
    else:
        st.caption("⚠️ 請先選擇採購類別")
    
    st.divider()
    
    # 自訂關鍵字
    st.subheader("🛡️ 自訂監測")
    custom_keywords = st.text_area(
        "敏感詞 (逗號分隔)",
        placeholder="例如：乖乖, 特殊, 獨家",
        help="輸入需額外監測的關鍵字"
    )
    
    return budget, custom_keywords, funding_source


def _show_vendor_qualification(category: str):
    """顯示廠商資格要求"""
    qualifications = {
        "💻 電腦及週邊設備": {
            "廠商資格": "營業項目列有「資料儲存及處理設備製造業」、「事務性機器設備批發業」、「電腦及事務性機器設備零售業」",
            "應繳證件": "公司登記證明文件或商業登記證明文件",
            "法令依據": "公司法、商業登記法"
        },
        "🏗️ 營繕工程": {
            "廠商資格": "甲/乙/丙等綜合營造業、土木包工業或專業營造業",
            "應繳證件": "1.承攬工程手冊 2.營造業登記證",
            "承攬限額": "甲等:資本額10倍 / 乙等:9,000萬 / 丙等:2,700萬 / 土木包工:720萬",
            "法令依據": "營造業法第4、7條"
        },
        "🔧 室內裝修工程": {
            "廠商資格": "營造業 或 室內裝修業（營業項目列有從事室內裝修施工之業務）",
            "應繳證件": "室內裝修業登記證",
            "法令依據": "建築物室內裝修管理辦法第5、10條"
        },
        "❄️ 冷凍空調工程": {
            "廠商資格": "特等/甲等/乙等/丙等冷凍空調業",
            "應繳證件": "冷凍空調業登記證",
            "承攬限額": "特等:1000噸↑ / 甲等:500~1000噸 / 乙等:100~500噸 / 丙等:100噸↓",
            "法令依據": "冷凍空調業管理條例第5、9條"
        },
        "⚡ 電器承裝工程": {
            "廠商資格": "甲專級/甲級/乙級/丙級承裝業",
            "應繳證件": "電器承裝業登記證",
            "法令依據": "電器承裝業管理規則第3、4條"
        },
        "🚿 自來水管工程": {
            "廠商資格": "甲等/乙等/丙等自來水管承裝商",
            "應繳證件": "1.自來水管承裝商營業許可證書 2.承辦工程手冊",
            "承攬限額": "乙等:100萬↓ / 丙等:50萬↓",
            "法令依據": "自來水管承裝商管理辦法"
        },
        "🔥 消防設備工程": {
            "廠商資格": "消防安全設備安裝工程業",
            "應繳證件": "1.消防設備師/士證書 2.公司登記證明文件",
            "法令依據": "消防法第7條"
        },
        "🧹 清潔服務": {
            "廠商資格": "營業項目列有「建築物清潔服務業」、「公寓大廈管理服務業」",
            "應繳證件": "公司登記證明文件或商業登記證明文件",
            "法令依據": "公司法、商業登記法"
        },
        "🛡️ 保全服務": {
            "廠商資格": "保全業",
            "應繳證件": "公司登記證明文件",
            "法令依據": "保全業法第3條"
        },
        "🚐 遊覽車/客運租用": {
            "廠商資格": "遊覽車客運業、公路汽車客運業或市區汽車客運業",
            "應繳證件": "汽車運輸業營業執照",
            "法令依據": "公路法第34條、汽車運輸業管理規則"
        },
        "🚗 小客車租賃": {
            "廠商資格": "甲種或乙種小客車租賃業",
            "應繳證件": "汽車運輸業營業執照",
            "法令依據": "公路法第34條、汽車運輸業管理規則"
        },
        "🗑️ 廢棄物清除處理": {
            "廠商資格": "廢棄物清除業(甲/乙/丙級)或廢棄物處理業",
            "應繳證件": "廢棄物清除/處理許可證",
            "法令依據": "廢棄物清理法、公民營廢棄物清除處理機構許可管理辦法"
        },
        "✈️ 旅行服務": {
            "廠商資格": "國外:綜合或甲種旅行業 / 國內:綜合、甲種或乙種旅行業",
            "應繳證件": "旅行業執照",
            "法令依據": "旅行業管理規則第3條"
        },
        "💊 醫療器材/藥品": {
            "廠商資格": "營業項目列有「醫療器材製造/批發/零售業」或「西藥/中藥製造/批發/零售業」",
            "應繳證件": "藥商許可執照",
            "法令依據": "藥事法第14、27、40條"
        },
        "💉 健康檢查": {
            "廠商資格": "經地方衛生主管機關核准登記之醫療機構 或 勞動部認可之醫療機構",
            "應繳證件": "1.開業執照 2.評鑑合格證明或勞動部認可函",
            "法令依據": "醫療法第15條、辦理勞工體格與健康檢查醫療機構認可及管理辦法"
        },
        "🖥️ 資訊服務": {
            "廠商資格": "營業項目列有「資訊軟體服務業」、「資料處理服務業」、「電子資訊供應服務業」",
            "應繳證件": "公司登記證明文件或商業登記證明文件",
            "法令依據": "公司法、商業登記法"
        },
        "📐 建築技術服務": {
            "廠商資格": "建築師事務所 或 工程技術顧問業 或 專業技師事務所",
            "應繳證件": "1.開業證書/登記證 2.公會會員證 3.技師執業執照",
            "法令依據": "建築師法第16、28條、技師法第8條、工程技術顧問公司管理條例"
        },
    }
    
    if category in qualifications:
        info = qualifications[category]
        st.info(f"**{category}**")
        for key, value in info.items():
            st.caption(f"📌 **{key}**：{value}")


def render_score_section(result: AuditResult):
    """渲染分數統計區塊"""
    from ui.styles import get_score_gauge_html, get_stat_card_html
    
    stat_cols = st.columns([1.2, 1, 1])
    
    with stat_cols[0]:
        st.markdown(get_score_gauge_html(result.score), unsafe_allow_html=True)
    
    with stat_cols[1]:
        st.markdown(
            get_stat_card_html(str(result.critical_count), "嚴重問題", "#e74c3c"),
            unsafe_allow_html=True
        )
    
    with stat_cols[2]:
        st.markdown(
            get_stat_card_html(str(len(result.issues)), "總問題數", "#3498db"),
            unsafe_allow_html=True
        )


def render_issues_list(issues: List[Issue]):
    """渲染問題列表"""
    from ui.styles import get_issue_card_html
    
    if not issues:
        st.success("✅ 恭喜！本規格書未發現明顯違規事項。")
        st.balloons()
        return
    
    # 依嚴重程度排序
    sorted_issues = sorted(
        issues,
        key=lambda x: x.severity.score_deduction,
        reverse=True
    )
    
    for i, issue in enumerate(sorted_issues):
        st.markdown(get_issue_card_html(issue, i), unsafe_allow_html=True)
