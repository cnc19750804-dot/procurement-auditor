"""
康寧大學採購規格書審查系統 v2.0
=============================================
整合式介面 - 統一輸入、統一產出

流程：
1. 填寫採購案基本資料
2. 輸入/上傳規格書內容
3. 審查並產生所有文件
"""

import streamlit as st
from datetime import datetime
import json
import os
import sys

# 設定模組路徑
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 匯入自訂模組
from models.data_models import CaseInfo, AuditResult, Severity
from rules.rule_database import TemplateDatabase
from analyzers.analyzer import ProcurementAnalyzer, ContentOptimizer
from generators.document import (
    AuditReportGenerator, 
    SpecificationDocGenerator, 
    AuditLogger,
    JSONExporter
)
from generators.contract_generator import ContractGenerator
from generators.requisition_generator import RequisitionFormGenerator
from utils.helpers import PDFExtractor, TextHighlighter, InputValidator
from ui.styles import MAIN_CSS, get_highlighted_content_html


def init_page():
    """初始化頁面"""
    st.set_page_config(
        page_title="康寧大學採購規格書審查系統",
        page_icon="⚖️",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    st.markdown(MAIN_CSS, unsafe_allow_html=True)


def render_header():
    """渲染遊戲化頁首"""
    st.markdown("""
    <div class='game-title'>
        <h1>🎮 採購規格書審查系統</h1>
        <p>🏫 康寧大學 ｜ 讓採購作業變得簡單有趣</p>
    </div>
    """, unsafe_allow_html=True)
    
    # 顯示進度條
    render_progress_bar()


def render_progress_bar():
    """渲染遊戲化進度條"""
    # 計算完成度
    step1_done = bool(st.session_state.get("case_name")) and bool(st.session_state.get("budget", 0) > 0)
    step2_done = bool(st.session_state.get("spec_content"))
    step3_done = bool(st.session_state.get("audit_result"))
    
    current_step = 1
    if step1_done:
        current_step = 2
    if step2_done:
        current_step = 3
    if step3_done:
        current_step = 4
    
    # 計算經驗值
    exp_points = 0
    if step1_done: exp_points += 30
    if step2_done: exp_points += 40
    if step3_done: exp_points += 30
    
    col1, col2, col3 = st.columns([2, 3, 1])
    
    with col1:
        st.markdown(f"""
        <div style='background: white; padding: 12px 20px; border-radius: 12px; display: flex; align-items: center; gap: 12px;'>
            <span style='font-size: 1.5rem;'>⭐</span>
            <div>
                <div style='font-size: 0.8rem; color: #6b7280;'>經驗值</div>
                <div style='font-size: 1.3rem; font-weight: 700; color: #4f46e5;'>{exp_points} / 100 EXP</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        # 進度條
        progress_html = f"""
        <div style='background: white; padding: 16px 24px; border-radius: 12px;'>
            <div style='display: flex; justify-content: space-between; margin-bottom: 8px;'>
                <span style='font-size: 0.85rem; color: #6b7280;'>任務進度</span>
                <span style='font-size: 0.85rem; font-weight: 600; color: #4f46e5;'>{current_step-1}/3 完成</span>
            </div>
            <div style='background: #e5e7eb; height: 8px; border-radius: 4px; overflow: hidden;'>
                <div style='background: linear-gradient(90deg, #667eea, #764ba2); height: 100%; width: {exp_points}%; transition: width 0.5s ease;'></div>
            </div>
        </div>
        """
        st.markdown(progress_html, unsafe_allow_html=True)
    
    with col3:
        # 等級顯示
        level = 1
        if exp_points >= 30: level = 2
        if exp_points >= 70: level = 3
        if exp_points >= 100: level = 4
        
        level_emoji = ["🥉", "🥈", "🥇", "👑"][level-1]
        level_name = ["新手", "見習", "專家", "大師"][level-1]
        
        st.markdown(f"""
        <div style='background: linear-gradient(135deg, #667eea, #764ba2); padding: 12px 20px; border-radius: 12px; text-align: center; color: white;'>
            <div style='font-size: 1.5rem;'>{level_emoji}</div>
            <div style='font-size: 0.85rem;'>Lv.{level} {level_name}</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)


def render_step1_basic_info():
    """步驟1：採購案基本資料 - 遊戲化任務"""
    
    # 計算此步驟完成度
    fields_filled = sum([
        bool(st.session_state.get("case_name")),
        bool(st.session_state.get("budget", 0) > 0),
        bool(st.session_state.get("procurement_category")),
        bool(st.session_state.get("requesting_unit")),
    ])
    completion = int(fields_filled / 4 * 100)
    
    # 任務卡片標題
    status_icon = "✅" if completion == 100 else "🎯"
    st.markdown(f"""
    <div class='quest-card {"completed" if completion == 100 else ""}'>
        <div class='quest-title'>{status_icon} 任務一：建立採購案檔案</div>
        <div class='quest-desc'>填寫基本資料，解鎖後續任務 ｜ 完成度 {completion}%</div>
        <div style='background: #e5e7eb; height: 6px; border-radius: 3px; margin-top: 12px; overflow: hidden;'>
            <div style='background: linear-gradient(90deg, #10b981, #059669); height: 100%; width: {completion}%; transition: width 0.3s;'></div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    with st.expander("💡 任務指南", expanded=False):
        st.markdown("""
        🎮 **任務目標**：填寫採購案的基本資訊
        
        📋 **必要資訊**：
        - 採購案名稱（必填）
        - 預算金額（必填）
        - 採購類別
        - 請購單位
        
        🎁 **完成獎勵**：解鎖「輸入規格書」任務，獲得 30 EXP
        """)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📌 基本資訊")
        
        case_number = st.text_input(
            "採購案號",
            value=st.session_state.get("case_number", ""),
            help="請款動支決行後可於採購簽呈意見中得知採購案號",
            key="case_number"
        )
        
        case_name = st.text_input(
            "採購名稱 *",
            value=st.session_state.get("case_name", ""),
            help="請填寫研發處專責會議通過之「名稱」",
            key="case_name"
        )
        
        # 請購單位資訊
        st.markdown("---")
        st.markdown("**📋 請購單位資訊**")
        
        requesting_unit = st.text_input(
            "請購單位 *",
            value=st.session_state.get("requesting_unit", ""),
            placeholder="例如：資訊中心、總務處",
            key="requesting_unit"
        )
        
        col_person1, col_person2 = st.columns([2, 1])
        with col_person1:
            requester_name = st.text_input(
                "請購人/計畫主持人 *",
                value=st.session_state.get("requester_name", ""),
                placeholder="請填寫姓名",
                key="requester_name"
            )
        with col_person2:
            unit_phone = st.text_input(
                "分機 *",
                value=st.session_state.get("unit_phone", ""),
                placeholder="例如：1234",
                key="unit_phone"
            )
        
        unit_supervisor = st.text_input(
            "單位主管 *",
            value=st.session_state.get("unit_supervisor", ""),
            placeholder="請填寫單位主管姓名",
            key="unit_supervisor"
        )
        
        st.markdown("---")
        
        # 採購類別
        category_options = [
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
        ]
        procurement_category = st.selectbox(
            "採購類別 *",
            options=category_options,
            key="procurement_category"
        )
        
        # 顯示該類別的廠商資格要求
        if procurement_category != "-- 請選擇 --":
            from rules.vendor_qualification import get_qualification_for_category, VendorQualificationDatabase, CATEGORY_MAPPING
            db_category = CATEGORY_MAPPING.get(procurement_category)
            if db_category:
                cat_data = VendorQualificationDatabase.get_category(db_category)
                if cat_data:
                    with st.expander(f"📋 {procurement_category} 廠商資格要求", expanded=False):
                        for qual in cat_data.qualifications:
                            st.markdown(f"**{qual.vendor_type}**")
                            if qual.capacity_limit and qual.capacity_limit != "無":
                                st.caption(f"承攬能力：{qual.capacity_limit}")
                            st.caption(f"應繳證件：{', '.join(qual.required_docs)}")
                            st.caption(f"法令依據：{', '.join(qual.legal_basis)}")
                            st.markdown("---")
        
        # 經費來源
        funding_source = st.selectbox(
            "經費來源 *",
            options=["校內款", "政府補助款", "補助款+配合款"],
            key="funding_source"
        )
        
        # 處理 pending_budget（從範本套用）
        if "pending_budget" in st.session_state:
            pending_val = st.session_state["pending_budget"]
            del st.session_state["pending_budget"]
            # 由於 widget 尚未實例化，這裡可以直接設定
            budget_default = pending_val
        else:
            budget_default = st.session_state.get("budget", 0)
        
        budget = st.number_input(
            "預算金額 (元) *",
            min_value=0,
            max_value=100000000,
            value=budget_default,
            step=10000,
            key="budget",
            help="請輸入本次採購的預算金額，不可為 0"
        )
        
        # 預算提示
        if budget == 0:
            st.markdown("""
            <div style='background: #fee2e2; border: 2px solid #ef4444; border-radius: 12px; padding: 16px; margin-top: 8px;'>
                <div style='color: #991b1b; font-weight: 600; font-size: 1.1rem;'>
                    ⛔ 預算金額不可為 0
                </div>
                <div style='color: #991b1b; margin-top: 8px;'>
                    請輸入正確的預算金額，否則無法進行審查
                </div>
            </div>
            """, unsafe_allow_html=True)
        elif budget > 0:
            # 檢查經費來源決定適用法規
            funding = st.session_state.get("funding_source", "校內款")
            is_gov_subsidy = "補助" in funding or "政府" in funding
            
            if is_gov_subsidy:
                # 政府補助款適用政府採購法
                if budget < 100000:
                    st.markdown("""
                    <div style='background: #ecfdf5; border-radius: 8px; padding: 10px; margin-top: 8px;'>
                        <div style='color: #065f46; font-weight: 500;'>💡 未達10萬：小額採購</div>
                        <div style='color: #065f46; font-size: 0.85rem; margin-top: 4px;'>
                            可逕洽廠商採購。若共契有供貨，<b>建議優先使用共契</b>。<br>
                            <span style='color: #6b7280;'>法源：採購法第49條、共同供應契約實施辦法第5條</span>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                elif budget < 1500000:
                    st.markdown("""
                    <div style='background: #fef3c7; border-radius: 8px; padding: 10px; margin-top: 8px;'>
                        <div style='color: #92400e; font-weight: 500;'>💡 10萬~150萬：公開取得或共同供應契約</div>
                        <div style='color: #92400e; font-size: 0.85rem; margin-top: 4px;'>
                            ① 若共契有供貨 → <b>應優先使用共同供應契約</b><br>
                            ② 若共契無供貨 → 公開取得報價單或公開招標<br>
                            <span style='color: #6b7280;'>法源：採購法第22條第1項第7款、共同供應契約實施辦法第5條</span>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                elif budget < 50000000:
                    st.markdown("""
                    <div style='background: #fee2e2; border-radius: 8px; padding: 10px; margin-top: 8px;'>
                        <div style='color: #991b1b; font-weight: 500;'>💡 150萬~5000萬：公開招標或共同供應契約</div>
                        <div style='color: #991b1b; font-size: 0.85rem; margin-top: 4px;'>
                            ① 若共契有供貨 → <b>可使用共同供應契約</b>（免招標）<br>
                            ② 若共契無供貨 → 須公開招標並刊登政府採購公報<br>
                            <span style='color: #6b7280;'>法源：採購法第19條、共同供應契約實施辦法第5條、第6條</span>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown("""
                    <div style='background: #fee2e2; border: 2px solid #dc2626; border-radius: 8px; padding: 10px; margin-top: 8px;'>
                        <div style='color: #991b1b; font-weight: 600;'>⚠️ 5000萬以上：查核金額以上採購</div>
                        <div style='color: #991b1b; font-size: 0.85rem; margin-top: 4px;'>
                            <b>不得利用共同供應契約</b>（除經上級機關核准）<br>
                            須公開招標並刊登政府採購公報。<br>
                            <span style='color: #6b7280;'>法源：共同供應契約實施辦法第6條第4項</span>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                # 校內款適用校內採購辦法
                if budget < 150000:
                    st.caption("💡 未達15萬：可逕行採購（校內款）")
                elif budget < 1500000:
                    st.caption("💡 15萬~150萬：公開徵求或招標（校內款）")
                elif budget < 5000000:
                    st.caption("💡 150萬~500萬：公開招標（校內款）")
                else:
                    st.caption("💡 500萬以上：須採購小組審議（校內款）")
    
    with col2:
        st.subheader("📅 履約條件")
        
        delivery_location = st.text_input(
            "交貨地點 *",
            value=st.session_state.get("delivery_location", ""),
            help="請敘明辦公室、教室、專業教室名稱及代號",
            placeholder="例如：資訊中心 A401 電腦教室",
            key="delivery_location"
        )
        
        requirement_desc = st.text_area(
            "需求說明",
            value=st.session_state.get("requirement_desc", ""),
            help="請填寫研發處專責會議通過之需求說明",
            height=80,
            key="requirement_desc"
        )
        
        col_d1, col_d2 = st.columns(2)
        with col_d1:
            delivery_days = st.number_input(
                "交貨天數 *",
                min_value=1,
                max_value=365,
                value=int(st.session_state.get("delivery_days", 30)),
                key="delivery_days",
                help="自決標次日起算的交貨期限天數"
            )
        with col_d2:
            delivery_type = st.selectbox(
                "計算方式",
                options=["日曆天", "工作天"],
                key="delivery_type",
                help="選擇交貨期限的計算方式"
            )
        
        # 顯示日曆天/工作天說明 - 使用更明顯的提示框
        if delivery_type == "日曆天":
            st.markdown("""
            <div style='background: #dbeafe; border-radius: 8px; padding: 12px; margin: 8px 0;'>
                <div style='color: #1e40af; font-weight: 500;'>📅 日曆天說明</div>
                <div style='color: #1e40af; font-size: 0.9rem; margin-top: 4px;'>
                    包含<b>週六、週日及國定假日</b>，連續計算。<br>
                    例：30 日曆天 = 完整 30 天（含假日）
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div style='background: #fef3c7; border-radius: 8px; padding: 12px; margin: 8px 0;'>
                <div style='color: #92400e; font-weight: 500;'>📅 工作天說明</div>
                <div style='color: #92400e; font-size: 0.9rem; margin-top: 4px;'>
                    <b>不含</b>週六、週日及國定假日。<br>
                    例：30 工作天 ≈ 42 日曆天（約多 40%）<br>
                    ⚠️ 廠商實際可用時間較長，適合較複雜的案件
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        # 交貨期限合理性檢核（過短可能限制競爭）
        if budget > 0:
            # 根據預算金額設定建議最低交貨天數
            if budget >= 10_000_000:
                min_days, reason = 60, "巨額採購"
            elif budget >= 1_500_000:
                min_days, reason = 45, "公開招標案"
            elif budget >= 500_000:
                min_days, reason = 30, "中型採購"
            elif budget >= 150_000:
                min_days, reason = 14, "公開徵求"
            else:
                min_days, reason = 7, "小額採購"
            
            # 換算實際天數
            actual_days = delivery_days
            if delivery_type == "工作天":
                actual_days = int(delivery_days * 1.4)
            
            # 檢查是否過短
            if actual_days < min_days * 0.5:
                st.error(f"""
                    🚨 **交貨期限疑慮**
                    
                    本案預算 **{budget:,}** 元（{reason}），
                    交貨期限僅 **{delivery_days} {delivery_type}**，明顯過短！
                    
                    建議最低天數：**{min_days} 天**
                    
                    ⚠️ 交貨期過短可能涉及限制競爭或圖利特定廠商
                """)
            elif actual_days < min_days:
                st.warning(f"""
                    ⚠️ **交貨期限偏短**
                    
                    本案預算 {budget:,} 元（{reason}），
                    交貨期限 {delivery_days} {delivery_type}，
                    低於建議最低 {min_days} 天
                    
                    請確認是否有足夠廠商可於此期限內交貨
                """)
        
        # 教育部補助款核銷期限檢核
        if funding_source in ["政府補助款", "補助款+配合款"]:
            from datetime import datetime, timedelta
            today = datetime.now()
            
            # 計算預計交貨日期
            if delivery_type == "日曆天":
                expected_delivery = today + timedelta(days=delivery_days)
            else:
                # 工作天：粗估乘以 1.4
                expected_delivery = today + timedelta(days=int(delivery_days * 1.4))
            
            # 計算今年底與安全期限（需預留至少30天核銷作業時間）
            year_end = datetime(today.year, 12, 31)
            safe_deadline = datetime(today.year, 11, 30)  # 11月底前交貨最安全
            
            # 計算距離年底剩餘天數
            days_to_year_end = (year_end - today).days
            days_to_safe_deadline = (safe_deadline - today).days
            
            # 顯示核銷警告
            if expected_delivery > year_end:
                st.error(f"""
                    🚨 **教育部補助款核銷警告**
                    
                    預計交貨日期：{expected_delivery.strftime('%Y/%m/%d')}（超過年底）
                    
                    教育部補助款須於每年 **12月31日** 前完成核銷。
                    交貨後還需辦理驗收、付款、核銷等作業，
                    **此交貨期限將無法完成核銷！**
                    
                    建議：縮短交貨天數或調整經費來源
                """)
            elif expected_delivery > safe_deadline:
                remaining_days = (year_end - expected_delivery).days
                st.warning(f"""
                    ⚠️ **教育部補助款核銷提醒**
                    
                    預計交貨日期：{expected_delivery.strftime('%Y/%m/%d')}
                    距離年底剩餘：**{remaining_days} 天**
                    
                    交貨後仍需辦理：
                    - 驗收作業：約 3-7 天
                    - 付款核銷：約 7-14 天
                    - 教育部結報：約 7-14 天
                    
                    ⚠️ 時間較緊迫，建議提前交貨或確認核銷時程
                """)
            else:
                st.success(f"""
                    ✅ 預計交貨：{expected_delivery.strftime('%Y/%m/%d')}，
                    距年底 {(year_end - expected_delivery).days} 天，核銷時間充裕
                """)
        
        col_w1, col_w2 = st.columns(2)
        with col_w1:
            warranty_years = st.number_input(
                "保固年數 *",
                min_value=1,
                max_value=10,
                value=int(st.session_state.get("warranty_years", 1)),
                key="warranty_years"
            )
        with col_w2:
            st.markdown("<br>", unsafe_allow_html=True)
            if warranty_years < 3:
                st.warning("⚠️ 低於3年需說明原因")
        
        # 保固低於3年的原因說明
        if warranty_years < 3:
            warranty_reason = st.text_input(
                "保固低於3年原因說明 *",
                value=st.session_state.get("warranty_reason", ""),
                placeholder="例如：依市場慣例本類產品保固期為1年",
                key="warranty_reason"
            )
    
    # 廠商資格與保證金（可收合）
    with st.expander("🏢 廠商資格設定", expanded=False):
        st.markdown("**投標廠商之基本資格（請勾選）：**")
        
        col_q1, col_q2 = st.columns(2)
        with col_q1:
            qual_registration = st.checkbox("廠商登記或設立之證明（必勾）", value=True, key="qual_registration")
            qual_company = st.checkbox("具公司登記", value=True, key="qual_company")
            qual_business = st.checkbox("具商業登記", key="qual_business")
            qual_credit = st.checkbox("廠商信用之證明（必勾）", value=True, key="qual_credit")
            qual_tax = st.checkbox("廠商納稅之證明", key="qual_tax")
        
        with col_q2:
            qual_capability = st.checkbox("具有製造、供應或承做能力之證明", key="qual_capability")
            qual_ontime = st.checkbox("具有如期履約之證明", key="qual_ontime")
            qual_skill = st.checkbox("具有專門技能之證明", key="qual_skill")
            qual_service = st.checkbox("具有維修、維護或售後服務能力之證明", key="qual_service")
        
        business_type = st.text_input(
            "營業項目列有",
            placeholder="例如：電腦設備買賣業",
            key="business_type"
        )
    
    with st.expander("💰 保證金設定", expanded=False):
        col_b1, col_b2, col_b3 = st.columns(3)
        
        with col_b1:
            bid_bond_percent = st.slider("押標金 (%)", 0, 5, 5, key="bid_bond_percent")
        
        with col_b2:
            need_performance_bond = st.radio(
                "履約保證金",
                options=["無需繳納", "需繳納"],
                index=0 if budget < 1500000 else 1,
                key="need_performance_bond"
            )
            if need_performance_bond == "需繳納":
                performance_bond_percent = st.slider("比例 (%)", 1, 10, 10, key="performance_bond_percent")
        
        with col_b3:
            warranty_bond_percent = st.slider("保固保證金 (%)", 0, 5, 3, key="warranty_bond_percent")
    
    with st.expander("📋 其他事項", expanded=False):
        col_o1, col_o2 = st.columns(2)
        
        with col_o1:
            need_expansion = st.radio("後續擴充", ["不需要", "需要"], key="need_expansion")
            if need_expansion == "需要":
                expansion_desc = st.text_area("擴充說明", key="expansion_desc", height=80)
        
        with col_o2:
            need_site_visit = st.radio("現場勘查", ["不需要", "需要"], key="need_site_visit")
            if need_site_visit == "需要":
                site_contact = st.text_input("聯絡人", key="site_contact")
                site_phone = st.text_input("聯絡電話", key="site_phone")
    
    # 廠商應提供文件
    with st.expander("📄 廠商應提供文件", expanded=False):
        # 處理 pending 機制 - 在 checkbox 建立之前設定預設值
        all_doc_keys = [
            "doc_factory_cert", "doc_origin_cert", "doc_warranty_cert", 
            "doc_auth_cert", "doc_compliance_cert", "doc_inspection",
            "doc_calibration", "doc_test_record", "doc_safety_cert",
            "doc_env_cert", "doc_warranty_book", "doc_manual",
            "doc_quick_guide", "doc_driver_cd", "doc_training"
        ]
        
        doc_mapping = {
            "出廠證明": "doc_factory_cert",
            "產地證明": "doc_origin_cert",
            "原廠保證書": "doc_warranty_cert",
            "原廠授權書": "doc_auth_cert",
            "合格證明": "doc_compliance_cert",
            "檢驗報告": "doc_inspection",
            "校正報告": "doc_calibration",
            "測試紀錄": "doc_test_record",
            "安全認證": "doc_safety_cert",
            "環保標章": "doc_env_cert",
            "節能標章": "doc_env_cert",
            "保固書": "doc_warranty_book",
            "使用手冊": "doc_manual",
            "快速安裝指南": "doc_quick_guide",
            "驅動程式": "doc_driver_cd",
            "教育訓練": "doc_training",
        }
        
        # 處理清除全部
        if "pending_clear_docs" in st.session_state:
            st.session_state.pop("pending_clear_docs")
            for key in all_doc_keys:
                st.session_state[key] = False
            st.session_state["doc_other_enabled"] = False
            st.session_state["doc_other_text"] = ""
        
        # 處理範本帶入的文件
        if "pending_required_docs" in st.session_state:
            pending_docs = st.session_state.pop("pending_required_docs")
            # 先重置所有文件勾選
            for key in all_doc_keys:
                st.session_state[key] = False
            # 根據範本設定勾選
            for doc_name in pending_docs:
                for keyword, key in doc_mapping.items():
                    if keyword in doc_name:
                        st.session_state[key] = True
                        break
        
        # 處理依類別帶入的文件
        if "pending_category_docs" in st.session_state:
            pending_docs = st.session_state.pop("pending_category_docs")
            # 先重置所有文件勾選
            for key in all_doc_keys:
                st.session_state[key] = False
            # 設定建議的文件
            for doc_key in pending_docs:
                st.session_state[doc_key] = True
        
        # 處理其他文件
        if "pending_doc_other_enabled" in st.session_state:
            st.session_state["doc_other_enabled"] = st.session_state.pop("pending_doc_other_enabled")
        if "pending_doc_other_text" in st.session_state:
            st.session_state["doc_other_text"] = st.session_state.pop("pending_doc_other_text")
        
        st.markdown("**請勾選廠商交貨時應提供之文件：**")
        
        # 依採購類別帶入建議按鈕
        col_suggest, col_clear = st.columns([2, 1])
        with col_suggest:
            if st.button("🎯 依採購類別帶入建議", type="secondary", use_container_width=True):
                # 根據採購類別設定建議文件
                category = st.session_state.get("procurement_category", "")
                
                # 定義各類別建議文件（key 必須與採購類別選項完全匹配或包含關鍵字）
                category_docs = {
                    # 財物類
                    "📦 一般財物": {
                        "docs": ["doc_factory_cert", "doc_warranty_cert", "doc_warranty_book", "doc_manual"],
                        "other": ""
                    },
                    "💻 電腦及週邊設備": {
                        "docs": ["doc_factory_cert", "doc_warranty_cert", "doc_safety_cert", "doc_env_cert", "doc_warranty_book", "doc_manual"],
                        "other": ""
                    },
                    "💊 醫療器材/藥品": {
                        "docs": ["doc_factory_cert", "doc_warranty_cert", "doc_compliance_cert", "doc_inspection", "doc_calibration", "doc_warranty_book", "doc_manual", "doc_training"],
                        "other": "衛福部醫療器材許可證\n操作人員訓練證明"
                    },
                    # 工程類
                    "🏗️ 營繕工程": {
                        "docs": ["doc_compliance_cert", "doc_inspection", "doc_test_record", "doc_warranty_book"],
                        "other": "施工計畫書\n竣工圖\n材料出廠證明\n品質保證書"
                    },
                    "🔧 室內裝修工程": {
                        "docs": ["doc_compliance_cert", "doc_inspection", "doc_test_record", "doc_warranty_book"],
                        "other": "建材出廠證明\n施工計畫書\n竣工圖\n消防安全設備檢查表"
                    },
                    "❄️ 冷凍空調工程": {
                        "docs": ["doc_factory_cert", "doc_compliance_cert", "doc_inspection", "doc_test_record", "doc_warranty_book", "doc_manual"],
                        "other": "冷媒充填證明\n壓力測試報告"
                    },
                    "⚡ 電器承裝工程": {
                        "docs": ["doc_compliance_cert", "doc_inspection", "doc_test_record", "doc_warranty_book"],
                        "other": "施工計畫書\n竣工圖\n電氣檢測報告\n接地電阻測試報告"
                    },
                    "🚿 自來水管工程": {
                        "docs": ["doc_compliance_cert", "doc_inspection", "doc_test_record", "doc_warranty_book"],
                        "other": "施工計畫書\n竣工圖\n水質檢測報告\n管線試壓報告"
                    },
                    "🔥 消防設備工程": {
                        "docs": ["doc_factory_cert", "doc_compliance_cert", "doc_inspection", "doc_test_record", "doc_warranty_book"],
                        "other": "消防安全設備檢修申報書\n消防設備師簽證"
                    },
                    # 勞務類
                    "🧹 清潔服務": {
                        "docs": ["doc_warranty_book"],
                        "other": "派駐人員名冊\n勞健保投保證明\n責任險保單"
                    },
                    "🛡️ 保全服務": {
                        "docs": ["doc_warranty_book"],
                        "other": "保全業許可證\n派駐人員名冊\n勞健保投保證明\n責任險保單"
                    },
                    "🚐 遊覽車/客運租用": {
                        "docs": ["doc_warranty_book"],
                        "other": "公路汽車客運業營業執照\n車輛行照\n乘客責任險保單\n駕駛人職業駕照"
                    },
                    "🚗 小客車租賃": {
                        "docs": ["doc_warranty_book"],
                        "other": "汽車運輸業營業執照\n車輛行照\n乘客責任險保單"
                    },
                    "🗑️ 廢棄物清除處理": {
                        "docs": ["doc_compliance_cert", "doc_warranty_book"],
                        "other": "廢棄物清除許可證\n車輛行照\n環保署核發許可文件"
                    },
                    "✈️ 旅行服務": {
                        "docs": ["doc_warranty_book"],
                        "other": "旅行業執照\n旅遊平安險保單\n行程表"
                    },
                    "💉 健康檢查": {
                        "docs": ["doc_warranty_book"],
                        "other": "醫療機構開業執照\n醫事人員執照\n檢驗設備校正證明"
                    },
                    # 資訊類
                    "🖥️ 資訊服務": {
                        "docs": ["doc_test_record", "doc_warranty_book", "doc_manual", "doc_training"],
                        "other": "系統分析設計文件\n原始碼及技術文件\n弱點掃描報告\n資安檢測報告"
                    },
                    # 其他
                    "📐 建築技術服務": {
                        "docs": ["doc_warranty_book"],
                        "other": "建築師簽證\n設計圖說\n監造報告"
                    },
                }
                
                # 直接比對（完全匹配）
                suggestion = category_docs.get(category)
                
                # 如果沒找到，嘗試部分匹配
                if not suggestion and category and category != "-- 請選擇 --":
                    for key, value in category_docs.items():
                        # 移除 emoji 後比對
                        key_text = key[2:].strip() if len(key) > 2 else key
                        cat_text = category[2:].strip() if len(category) > 2 else category
                        if key_text in cat_text or cat_text in key_text:
                            suggestion = value
                            break
                
                if suggestion:
                    # 使用 pending 機制
                    st.session_state["pending_category_docs"] = suggestion["docs"]
                    if suggestion["other"]:
                        st.session_state["pending_doc_other_enabled"] = True
                        st.session_state["pending_doc_other_text"] = suggestion["other"]
                    else:
                        st.session_state["pending_doc_other_enabled"] = False
                        st.session_state["pending_doc_other_text"] = ""
                    
                    st.toast(f"✅ 已帶入「{category}」建議文件")
                    st.rerun()
                else:
                    st.warning("請先選擇採購類別")
        
        with col_clear:
            if st.button("🗑️ 清除全部", use_container_width=True):
                st.session_state["pending_clear_docs"] = True
                st.toast("已清除所有文件勾選")
                st.rerun()
        
        st.markdown("---")
        
        col_doc1, col_doc2, col_doc3 = st.columns(3)
        
        with col_doc1:
            st.markdown("**📋 證明文件**")
            doc_factory_cert = st.checkbox("出廠證明", key="doc_factory_cert")
            doc_origin_cert = st.checkbox("產地證明", key="doc_origin_cert")
            doc_warranty_cert = st.checkbox("原廠保證書", key="doc_warranty_cert")
            doc_auth_cert = st.checkbox("原廠授權書", key="doc_auth_cert")
            doc_compliance_cert = st.checkbox("合格證明", key="doc_compliance_cert")
        
        with col_doc2:
            st.markdown("**🔬 檢驗報告**")
            doc_inspection = st.checkbox("檢驗報告", key="doc_inspection")
            doc_calibration = st.checkbox("校正報告", key="doc_calibration")
            doc_test_record = st.checkbox("測試紀錄", key="doc_test_record")
            doc_safety_cert = st.checkbox("安全認證(如BSMI)", key="doc_safety_cert")
            doc_env_cert = st.checkbox("環保標章/節能標章", key="doc_env_cert")
        
        with col_doc3:
            st.markdown("**📖 使用文件**")
            doc_warranty_book = st.checkbox("保固書", key="doc_warranty_book", value=True)
            doc_manual = st.checkbox("使用手冊(中文)", key="doc_manual", value=True)
            doc_quick_guide = st.checkbox("快速安裝指南", key="doc_quick_guide")
            doc_driver_cd = st.checkbox("驅動程式光碟/下載", key="doc_driver_cd")
            doc_training = st.checkbox("教育訓練文件", key="doc_training")
        
        st.markdown("---")
        st.markdown("**📝 其他文件（自訂）**")
        
        # 其他文件輸入
        doc_other_enabled = st.checkbox("需要其他文件", key="doc_other_enabled")
        if doc_other_enabled:
            doc_other_text = st.text_area(
                "請說明其他需提供之文件",
                placeholder="例如：\n• 軟體授權證明\n• 系統架構圖\n• API文件\n• 資安檢測報告",
                height=100,
                key="doc_other_text"
            )
        
        # 顯示已勾選的文件清單
        selected_docs = []
        if doc_factory_cert: selected_docs.append("出廠證明")
        if doc_origin_cert: selected_docs.append("產地證明")
        if doc_warranty_cert: selected_docs.append("原廠保證書")
        if doc_auth_cert: selected_docs.append("原廠授權書")
        if doc_compliance_cert: selected_docs.append("合格證明")
        if doc_inspection: selected_docs.append("檢驗報告")
        if doc_calibration: selected_docs.append("校正報告")
        if doc_test_record: selected_docs.append("測試紀錄")
        if doc_safety_cert: selected_docs.append("安全認證(如BSMI)")
        if doc_env_cert: selected_docs.append("環保標章/節能標章")
        if doc_warranty_book: selected_docs.append("保固書")
        if doc_manual: selected_docs.append("使用手冊(中文)")
        if doc_quick_guide: selected_docs.append("快速安裝指南")
        if doc_driver_cd: selected_docs.append("驅動程式光碟/下載")
        if doc_training: selected_docs.append("教育訓練文件")
        
        if selected_docs:
            st.info(f"✅ 已選擇 **{len(selected_docs)}** 項文件：{', '.join(selected_docs)}")
    
    # 檢查必填欄位
    requesting_unit = st.session_state.get("requesting_unit", "")
    requester_name = st.session_state.get("requester_name", "")
    unit_supervisor = st.session_state.get("unit_supervisor", "")
    unit_phone = st.session_state.get("unit_phone", "")
    
    required_ok = all([
        case_name,
        procurement_category != "-- 請選擇 --",
        budget > 0,
        delivery_location,
        delivery_days > 0,
        warranty_years > 0,
        requesting_unit,
        requester_name,
        unit_supervisor,
        unit_phone
    ])
    
    # 顯示缺少的必填欄位提示
    if not required_ok:
        missing = []
        if not case_name:
            missing.append("採購名稱")
        if procurement_category == "-- 請選擇 --":
            missing.append("採購類別")
        if budget <= 0:
            missing.append("預算金額")
        if not delivery_location:
            missing.append("交貨地點")
        if delivery_days <= 0:
            missing.append("交貨天數")
        if warranty_years <= 0:
            missing.append("保固年數")
        if not requesting_unit:
            missing.append("請購單位")
        if not requester_name:
            missing.append("請購人/計畫主持人")
        if not unit_supervisor:
            missing.append("單位主管")
        if not unit_phone:
            missing.append("分機")
        
        if missing:
            st.warning(f"⚠️ 請填寫必填欄位：{', '.join(missing)}")
    
    return required_ok


def render_step2_spec_content():
    """步驟2：規格書內容 - 遊戲化任務"""
    
    # 計算完成度
    has_content = bool(st.session_state.get("spec_content"))
    completion = 100 if has_content else 0
    
    status_icon = "✅" if completion == 100 else "📝"
    st.markdown(f"""
    <div class='quest-card {"completed" if completion == 100 else ""}'>
        <div class='quest-title'>{status_icon} 任務二：準備規格書內容</div>
        <div class='quest-desc'>輸入或上傳規格書，AI 將協助您檢核 ｜ {'已完成 ✨' if has_content else '等待輸入...'}</div>
    </div>
    """, unsafe_allow_html=True)
    
    templates = TemplateDatabase.get_all()
    
    # 將範本按類別分組
    templates_by_category = {}
    for name, data in templates.items():
        category = data.get("category", "其他")
        if category not in templates_by_category:
            templates_by_category[category] = {}
        templates_by_category[category][name] = data
    
    # 採購類別到範本類別的映射
    procurement_to_template_mapping = {
        "📦 一般財物": "財物類",
        "💻 電腦及週邊設備": "資訊設備類",
        "🏗️ 營繕工程": "工程類",
        "🔧 室內裝修工程": "工程類",
        "❄️ 冷凍空調工程": "工程類",
        "⚡ 電器承裝工程": "工程類",
        "🚿 自來水管工程": "工程類",
        "🔥 消防設備工程": "工程類",
        "🧹 清潔服務": "勞務類",
        "🛡️ 保全服務": "勞務類",
        "🚐 遊覽車/客運租用": "勞務類",
        "🚗 小客車租賃": "勞務類",
        "🗑️ 廢棄物清除處理": "勞務類",
        "✈️ 旅行服務": "勞務類",
        "💊 醫療器材/藥品": "財物類",
        "💉 健康檢查": "勞務類",
        "🖥️ 資訊服務": "資訊設備類",
        "📐 建築技術服務": "勞務類",
    }
    
    # 取得步驟1選擇的採購類別
    procurement_category = st.session_state.get("procurement_category", "-- 請選擇 --")
    suggested_template_category = procurement_to_template_mapping.get(procurement_category, None)
    
    # 追蹤採購類別變更，自動連動範本類別
    last_procurement_category = st.session_state.get("_last_procurement_category", "")
    if procurement_category != last_procurement_category:
        # 採購類別有變更
        st.session_state["_last_procurement_category"] = procurement_category
        if suggested_template_category and suggested_template_category in templates_by_category:
            # 設定 pending 變數讓下次 rerun 時套用
            st.session_state["_pending_template_category"] = suggested_template_category
    
    # 處理 pending 的範本類別（在 selectbox 之前）
    if "_pending_template_category" in st.session_state:
        pending_cat = st.session_state.pop("_pending_template_category")
        st.session_state["template_category"] = pending_cat
    
    # 取得經費來源與預算金額（用於共契適用性判斷）
    funding_source = st.session_state.get("funding_source", "校內款")
    budget = st.session_state.get("budget", 0)
    is_subsidy = "補助" in funding_source or "教育部" in funding_source or "科技部" in funding_source or "國科會" in funding_source
    is_over_inspection_amount = budget >= 50_000_000
    
    # 範本選擇
    # 先加入共同供應契約範本搜尋功能
    st.markdown("##### 🔍 共同供應契約範本搜尋")
    
    # 常見錯誤態樣提醒
    with st.expander("🚨 共同供應契約常見錯誤態樣", expanded=False):
        st.markdown("""
        <div style='color: #991b1b; font-size: 0.95rem;'>
            <table style='width: 100%; border-collapse: collapse;'>
                <tr style='border-bottom: 1px solid #fecaca;'>
                    <td style='padding: 8px 0; vertical-align: top; width: 30px;'>❌</td>
                    <td style='padding: 8px 0;'><b>規避上限而分批訂購</b><br>
                    <span style='font-size: 0.85rem; color: #b91c1c;'>不得將同一採購需求拆分為多筆訂單以規避金額限制</span></td>
                </tr>
                <tr style='border-bottom: 1px solid #fecaca;'>
                    <td style='padding: 8px 0; vertical-align: top;'>❌</td>
                    <td style='padding: 8px 0;'><b>本契約價格高於市場行情，仍利用本契約辦理採購</b><br>
                    <span style='font-size: 0.85rem; color: #b91c1c;'>應先查價，發現價格高於市場行情者不得使用共契</span></td>
                </tr>
                <tr style='border-bottom: 1px solid #fecaca;'>
                    <td style='padding: 8px 0; vertical-align: top;'>❌</td>
                    <td style='padding: 8px 0;'><b>附加採購本契約以外之項目，非屬訂購產品相關配備或勞務</b><br>
                    <span style='font-size: 0.85rem; color: #b91c1c;'>附加採購僅限與主項產品相關之配件或服務</span></td>
                </tr>
                <tr style='border-bottom: 1px solid #fecaca;'>
                    <td style='padding: 8px 0; vertical-align: top;'>❌</td>
                    <td style='padding: 8px 0;'><b>口頭通知立約商履約後始補辦訂購程序</b><br>
                    <span style='font-size: 0.85rem; color: #b91c1c;'>應先完成訂購程序，再通知廠商履約</span></td>
                </tr>
                <tr>
                    <td style='padding: 8px 0; vertical-align: top;'>❌</td>
                    <td style='padding: 8px 0;'><b>付款前未依契約辦理驗收</b><br>
                    <span style='font-size: 0.85rem; color: #b91c1c;'>應依契約規定完成驗收程序後始得付款</span></td>
                </tr>
            </table>
        </div>
        """, unsafe_allow_html=True)
    
    # 共同供應契約實施辦法重點規定
    with st.expander("📜 共同供應契約實施辦法重點規定", expanded=False):
        st.markdown("""
        <div style='color: #4b5563; font-size: 0.9rem;'>
            • <b>第5條</b>：適用機關為中央機關及其所屬機關，或契約約定之適用機關<br>
            • <b>第6條</b>：查核金額（5,000萬）以上採購，不得利用共契（除非上級機關核准）<br>
            • <b>第9條</b>：發現共契價格高於市場行情者，不得利用共契採購<br>
            • <b>第11條</b>：共契期間含後續擴充最長2年
        </div>
        """, unsafe_allow_html=True)
    
    # 共同供應契約適用性提醒
    if not is_subsidy:
        st.warning(f"""
        **⚠️ 共同供應契約適用性提醒**
        
        目前經費來源為「**{funding_source}**」。
        
        依《共同供應契約實施辦法》第5條，共契適用機關為：
        - 中央各部會及其所屬機關
        - 直轄市、縣（市）政府及其所屬機關
        - 契約約定之其他適用機關
        
        **私立學校使用校內款**，原則上**不適用**共同供應契約。
        您仍可參考規格書範例作為採購規格參考。
        """)
    elif is_over_inspection_amount:
        st.error(f"""
        **🚫 超過查核金額，不得使用共同供應契約**
        
        本案預算金額 **{budget:,}** 元，已達查核金額（5,000萬元）。
        
        依《共同供應契約實施辦法》**第6條第4項**：
        「機關辦理查核金額以上之採購，不得利用本契約辦理訂購。但經上級機關核准者，不在此限。」
        
        如確有需要使用共契，請先報請上級機關核准。
        """)
    else:
        st.success(f"""
        **✅ 符合共同供應契約使用條件**
        
        經費來源：「**{funding_source}**」| 預算金額：**{budget:,}** 元（未達查核金額）
        
        依《共同供應契約實施辦法》規定，本案可使用共同供應契約。
        
        **⚠️ 注意事項（第9條）：** 使用前請先查價，若發現共契價格高於市場行情，不得利用共契採購。
        """)
    
    # 搜尋欄位
    col_search1, col_search2 = st.columns([3, 1])
    with col_search1:
        template_search_keyword = st.text_input(
            "搜尋關鍵字",
            placeholder="例如：影印機、碳粉、投影機、電腦、滾筒、顯示器",
            key="template_search_keyword"
        )
    with col_search2:
        st.markdown("<br>", unsafe_allow_html=True)
        template_search_btn = st.button("🔍 搜尋", key="template_search_btn")
    
    # 執行範本搜尋
    if template_search_btn and template_search_keyword:
        keyword = template_search_keyword.strip()
        matched_templates = []
        for name, data in templates.items():
            content = data.get("content", "")
            category = data.get("category", "")
            # 搜尋範本名稱、內容、類別
            if keyword in name or keyword in content or keyword in category:
                matched_templates.append((name, data))
        
        if matched_templates:
            st.session_state["template_search_results"] = matched_templates
            st.success(f"✅ 找到 {len(matched_templates)} 個共契範本")
        else:
            st.session_state["template_search_results"] = []
            st.warning("⚠️ 未找到相關範本，請嘗試其他關鍵字")
    
    # 顯示範本搜尋結果
    if "template_search_results" in st.session_state and st.session_state["template_search_results"]:
        st.markdown("---")
        st.markdown(f"**搜尋結果（{len(st.session_state['template_search_results'])} 個範本）：**")
        
        for i, (name, data) in enumerate(st.session_state["template_search_results"]):
            col_r1, col_r2, col_r3 = st.columns([3, 1, 1])
            with col_r1:
                st.markdown(f"**{name}**")
                st.caption(f"📁 {data.get('category', '未分類')} | 💰 建議預算 {data.get('budget_hint', 'N/A'):,} 元")
            with col_r2:
                # 預覽按鈕
                content = data.get("content", "")
                if content:
                    with st.popover("👁️ 預覽"):
                        st.text_area("規格書內容", content[:2000], height=300, disabled=True, key=f"tpl_preview_{i}")
            with col_r3:
                if st.button("✅ 套用", key=f"apply_search_tpl_{i}"):
                    template_content = data.get("content", "")
                    template_content = _clean_template_content(template_content)
                    st.session_state["pending_spec_content"] = template_content
                    
                    if "budget_hint" in data:
                        budget_val = st.session_state.get("budget", 0)
                        if not budget_val or budget_val == 0:
                            st.session_state["pending_budget"] = data["budget_hint"]
                    
                    if "required_documents" in data:
                        st.session_state["pending_required_docs"] = data["required_documents"]
                    
                    st.toast(f"✅ 已套用範本：{name}")
                    st.rerun()
        
        st.markdown("---")
    
    # 或使用下拉選單選擇範本
    st.markdown("##### 📂 依類別選擇範本")
    col_t1, col_t2 = st.columns([1, 2])
    with col_t1:
        category_list = ["-- 選擇類別 --"] + list(templates_by_category.keys())
        
        selected_category = st.selectbox(
            "📁 範本類別", 
            category_list, 
            key="template_category"
        )
        
        # 顯示連動提示
        if suggested_template_category and selected_category == suggested_template_category:
            st.caption(f"💡 已依據採購類別「{procurement_category}」自動選擇")
        elif procurement_category != "-- 請選擇 --" and not suggested_template_category:
            st.caption("ℹ️ 此採購類別無對應範本，請手動選擇")
    
    with col_t2:
        if selected_category != "-- 選擇類別 --" and selected_category in templates_by_category:
            template_names = list(templates_by_category[selected_category].keys())
            selected_template = st.selectbox("📄 選擇範本", ["-- 選擇範本 --"] + template_names, key="template_name")
            
            if selected_template != "-- 選擇範本 --":
                if st.button("✅ 套用範本", type="secondary"):
                    template_data = templates_by_category[selected_category][selected_template]
                    template_content = template_data.get("content", "")
                    
                    # 清理範本內容：移除數量和廠商應提供文件
                    template_content = _clean_template_content(template_content)
                    
                    # 使用 pending 機制設定內容
                    st.session_state["pending_spec_content"] = template_content
                    
                    # 如果範本有預算提示，也使用 pending 機制
                    if "budget_hint" in template_data:
                        budget_val = st.session_state.get("budget", 0)
                        if not budget_val or budget_val == 0:
                            st.session_state["pending_budget"] = template_data["budget_hint"]
                    
                    # 使用 pending 機制套用廠商應提供文件
                    if "required_documents" in template_data:
                        st.session_state["pending_required_docs"] = template_data["required_documents"]
                    
                    # 套用其他自訂文件
                    if "doc_other_text" in template_data and template_data["doc_other_text"]:
                        st.session_state["pending_doc_other_enabled"] = True
                        st.session_state["pending_doc_other_text"] = template_data["doc_other_text"]
                    
                    st.toast(f"✅ 已套用範本：{selected_template}")
                    st.rerun()
    
    st.divider()
    
    # 規格參考搜尋（從網路爬取）
    with st.expander("🌐 規格參考搜尋（學校採購公告/政府採購網/購物網站）", expanded=False):
        # 標題區塊 - 立體漸層效果
        st.markdown("""
        <div style='
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            border-radius: 16px;
            padding: 20px;
            margin-bottom: 20px;
            box-shadow: 0 10px 40px rgba(102, 126, 234, 0.4);
        '>
            <div style='color: white; font-size: 1.1rem; font-weight: 600; text-shadow: 0 2px 4px rgba(0,0,0,0.2);'>
                🔍 從多個來源搜尋產品規格
            </div>
            <div style='color: rgba(255,255,255,0.9); font-size: 0.85rem; margin-top: 8px;'>
                學校採購公告 • 政府電子採購網 • 各大購物網站
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # 搜尋關鍵字 - 卡片式設計
        st.markdown("""
        <div style='
            background: white;
            border-radius: 12px;
            padding: 16px;
            margin-bottom: 16px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.08);
            border: 1px solid #e5e7eb;
        '>
            <div style='color: #374151; font-weight: 600; margin-bottom: 8px;'>🔤 輸入搜尋關鍵字</div>
        </div>
        """, unsafe_allow_html=True)
        
        web_search_keyword = st.text_input(
            "搜尋關鍵字",
            placeholder="例如：影印機、投影機、筆記型電腦、碳粉匣",
            key="web_search_keyword",
            label_visibility="collapsed"
        )
        
        # 搜尋範圍勾選 - 立體卡片
        st.markdown("""
        <div style='
            background: linear-gradient(to bottom, #f8fafc, #f1f5f9);
            border-radius: 12px;
            padding: 16px;
            margin: 16px 0;
            box-shadow: 0 2px 8px rgba(0,0,0,0.06);
            border: 1px solid #e2e8f0;
        '>
            <div style='color: #475569; font-weight: 600; margin-bottom: 12px;'>📌 選擇搜尋範圍（可複選）</div>
        </div>
        """, unsafe_allow_html=True)
        
        col_chk1, col_chk2, col_chk3 = st.columns(3)
        with col_chk1:
            st.markdown("""
            <div style='
                background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%);
                border-radius: 10px;
                padding: 12px;
                text-align: center;
                box-shadow: 0 4px 12px rgba(251, 191, 36, 0.3);
                border: 2px solid #f59e0b;
            '>
                <div style='font-size: 1.5rem;'>🎓</div>
                <div style='color: #92400e; font-weight: 600; font-size: 0.85rem;'>學校採購</div>
            </div>
            """, unsafe_allow_html=True)
            search_edu = st.checkbox("學校採購公告", value=True, key="search_edu",
                                     help="搜尋各大學、高中職、國中小等學校的採購公告 (edu.tw)",
                                     label_visibility="collapsed")
        with col_chk2:
            st.markdown("""
            <div style='
                background: linear-gradient(135deg, #dbeafe 0%, #bfdbfe 100%);
                border-radius: 10px;
                padding: 12px;
                text-align: center;
                box-shadow: 0 4px 12px rgba(59, 130, 246, 0.3);
                border: 2px solid #3b82f6;
            '>
                <div style='font-size: 1.5rem;'>🏛️</div>
                <div style='color: #1e40af; font-weight: 600; font-size: 0.85rem;'>政府機關</div>
            </div>
            """, unsafe_allow_html=True)
            search_gov = st.checkbox("政府機關採購", value=True, key="search_gov",
                                     help="搜尋政府電子採購網的採購公告",
                                     label_visibility="collapsed")
        with col_chk3:
            st.markdown("""
            <div style='
                background: linear-gradient(135deg, #d1fae5 0%, #a7f3d0 100%);
                border-radius: 10px;
                padding: 12px;
                text-align: center;
                box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3);
                border: 2px solid #10b981;
            '>
                <div style='font-size: 1.5rem;'>🛒</div>
                <div style='color: #065f46; font-weight: 600; font-size: 0.85rem;'>購物網站</div>
            </div>
            """, unsafe_allow_html=True)
            search_shop = st.checkbox("購物網站", value=True, key="search_shop",
                                      help="搜尋 PChome、momo、蝦皮、Yahoo購物、博客來等購物網站的產品規格",
                                      label_visibility="collapsed")
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # 搜尋按鈕 - 立體效果
        col_btn1, col_btn2, col_btn3 = st.columns([1, 2, 1])
        with col_btn2:
            web_search_btn = st.button("🔍 開始搜尋", key="web_search_btn", type="primary", use_container_width=True)
        
        if web_search_btn and web_search_keyword:
            if not (search_edu or search_gov or search_shop):
                st.warning("⚠️ 請至少勾選一個搜尋範圍")
            else:
                # 組合搜尋來源
                sources = []
                if search_edu:
                    sources.append("學校")
                if search_gov:
                    sources.append("政府")
                if search_shop:
                    sources.append("購物網站")
                source_text = "、".join(sources)
                
                with st.spinner(f"🔍 搜尋 {source_text} 中..."):
                    try:
                        from utils.crawler import search_specs_multi
                        web_results = search_specs_multi(
                            web_search_keyword, 
                            search_edu=search_edu,
                            search_gov=search_gov,
                            search_shop=search_shop,
                            max_results=15
                        )
                        
                        if web_results:
                            st.session_state["web_search_results"] = web_results
                            # 統計各來源數量
                            edu_count = sum(1 for r in web_results if "學校" in r.source)
                            gov_count = sum(1 for r in web_results if "政府" in r.source)
                            shop_count = sum(1 for r in web_results if any(kw in r.source for kw in ["購物", "PChome", "momo", "蝦皮", "Yahoo", "博客來"]))
                            
                            msg_parts = []
                            if edu_count > 0:
                                msg_parts.append(f"🎓學校 {edu_count}")
                            if gov_count > 0:
                                msg_parts.append(f"🏛️政府 {gov_count}")
                            if shop_count > 0:
                                msg_parts.append(f"🛒購物 {shop_count}")
                            
                            msg = f"✅ 找到 {len(web_results)} 筆資料"
                            if msg_parts:
                                msg += f"（{' / '.join(msg_parts)}）"
                            st.success(msg)
                        else:
                            st.session_state["web_search_results"] = []
                            st.warning("⚠️ 未找到相關資料，請嘗試其他關鍵字")
                    except Exception as e:
                        st.error(f"❌ 搜尋失敗：{e}")
        
        # 顯示搜尋結果
        if "web_search_results" in st.session_state and st.session_state["web_search_results"]:
            st.markdown("---")
            
            # 分類顯示
            results = st.session_state["web_search_results"]
            edu_results = [r for r in results if "學校" in r.source]
            gov_results = [r for r in results if "政府" in r.source]
            shop_results = [r for r in results if any(kw in r.source for kw in ["PChome", "momo", "蝦皮", "Yahoo", "博客來", "購物"])]
            
            # 學校採購公告
            if edu_results:
                st.markdown("""
                <div style='
                    background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%);
                    border-radius: 12px;
                    padding: 12px 16px;
                    margin: 16px 0 12px 0;
                    box-shadow: 0 4px 12px rgba(251, 191, 36, 0.3);
                '>
                    <span style='font-size: 1.1rem; font-weight: 600; color: #92400e;'>🎓 學校採購公告</span>
                </div>
                """, unsafe_allow_html=True)
                
                for i, item in enumerate(edu_results):
                    st.markdown(f"""
                    <div style='
                        background: white;
                        border-radius: 10px;
                        padding: 14px 16px;
                        margin-bottom: 10px;
                        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
                        border-left: 4px solid #f59e0b;
                        transition: transform 0.2s, box-shadow 0.2s;
                    '>
                        <div style='font-weight: 600; color: #1f2937; margin-bottom: 6px;'>{item.title[:65]}{'...' if len(item.title) > 65 else ''}</div>
                        <div style='font-size: 0.85rem; color: #6b7280;'>🏫 {item.org} &nbsp;|&nbsp; 💰 {item.budget} &nbsp;|&nbsp; 📅 {item.date}</div>
                    </div>
                    """, unsafe_allow_html=True)
                    if item.url:
                        st.markdown(f"&nbsp;&nbsp;&nbsp;&nbsp;🔗 [查看標案詳情]({item.url})")
            
            # 政府採購公告
            if gov_results:
                st.markdown("""
                <div style='
                    background: linear-gradient(135deg, #dbeafe 0%, #bfdbfe 100%);
                    border-radius: 12px;
                    padding: 12px 16px;
                    margin: 16px 0 12px 0;
                    box-shadow: 0 4px 12px rgba(59, 130, 246, 0.3);
                '>
                    <span style='font-size: 1.1rem; font-weight: 600; color: #1e40af;'>🏛️ 政府機關採購公告</span>
                </div>
                """, unsafe_allow_html=True)
                
                for i, item in enumerate(gov_results):
                    st.markdown(f"""
                    <div style='
                        background: white;
                        border-radius: 10px;
                        padding: 14px 16px;
                        margin-bottom: 10px;
                        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
                        border-left: 4px solid #3b82f6;
                    '>
                        <div style='font-weight: 600; color: #1f2937; margin-bottom: 6px;'>{item.title[:65]}{'...' if len(item.title) > 65 else ''}</div>
                        <div style='font-size: 0.85rem; color: #6b7280;'>🏢 {item.org} &nbsp;|&nbsp; 💰 {item.budget} &nbsp;|&nbsp; 📅 {item.date}</div>
                    </div>
                    """, unsafe_allow_html=True)
                    if item.url:
                        st.markdown(f"&nbsp;&nbsp;&nbsp;&nbsp;🔗 [查看標案詳情]({item.url})")
            
            # 購物網站
            if shop_results:
                st.markdown("""
                <div style='
                    background: linear-gradient(135deg, #d1fae5 0%, #a7f3d0 100%);
                    border-radius: 12px;
                    padding: 12px 16px;
                    margin: 16px 0 12px 0;
                    box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3);
                '>
                    <span style='font-size: 1.1rem; font-weight: 600; color: #065f46;'>🛒 購物網站價格參考</span>
                </div>
                """, unsafe_allow_html=True)
                
                for i, item in enumerate(shop_results):
                    # 根據來源設定顏色
                    if "PChome" in item.source:
                        border_color = "#dc2626"
                    elif "momo" in item.source:
                        border_color = "#db2777"
                    elif "Yahoo" in item.source:
                        border_color = "#7c3aed"
                    elif "蝦皮" in item.source:
                        border_color = "#ea580c"
                    elif "博客來" in item.source:
                        border_color = "#0891b2"
                    else:
                        border_color = "#10b981"
                    
                    st.markdown(f"""
                    <div style='
                        background: white;
                        border-radius: 10px;
                        padding: 14px 16px;
                        margin-bottom: 10px;
                        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
                        border-left: 4px solid {border_color};
                    '>
                        <div style='font-weight: 600; color: #1f2937; margin-bottom: 6px;'>{item.title[:55]}{'...' if len(item.title) > 55 else ''}</div>
                        <div style='font-size: 0.85rem; color: #6b7280;'>{item.source} &nbsp;|&nbsp; {item.org} &nbsp;|&nbsp; 💰 {item.budget}</div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    col_link, col_spec = st.columns([3, 1])
                    with col_link:
                        if item.url:
                            st.markdown(f"&nbsp;&nbsp;&nbsp;&nbsp;🔗 [查看商品]({item.url})")
                    with col_spec:
                        if item.spec_content:
                            with st.popover("👁️ 規格"):
                                st.text_area("規格", item.spec_content[:1000], height=200, disabled=True, key=f"web_spec_{i}")
            
            # 提示訊息
            st.markdown("""
            <div style='
                background: linear-gradient(to right, #eff6ff, #f0fdf4);
                border-radius: 10px;
                padding: 12px 16px;
                margin-top: 16px;
                border: 1px solid #d1d5db;
            '>
                <span style='color: #4b5563;'>💡 <b>提示：</b>點擊連結可前往原始網站查看完整規格書，作為撰寫規格書的參考</span>
            </div>
            """, unsafe_allow_html=True)
    
    st.divider()
    
    # 上傳檔案
    uploaded_file = st.file_uploader(
        "📤 或上傳規格書檔案",
        type=["pdf", "docx", "doc", "txt"],
        key="spec_file"
    )
    
    if uploaded_file:
        with st.spinner("📖 讀取檔案中..."):
            if uploaded_file.name.endswith('.pdf'):
                result = PDFExtractor.extract(uploaded_file.read())
                if result.success:
                    st.session_state["spec_content"] = result.text
                    st.session_state["spec_version"] = st.session_state.get("spec_version", 0) + 1
                    st.toast(f"✅ 已讀取 PDF（{result.page_count} 頁）")
                    st.rerun()
                else:
                    st.error(f"❌ PDF 讀取失敗：{result.error_message}")
            elif uploaded_file.name.endswith(('.docx', '.doc')):
                try:
                    from docx import Document
                    import io
                    doc = Document(io.BytesIO(uploaded_file.read()))
                    text = "\n".join([p.text for p in doc.paragraphs if p.text.strip()])
                    st.session_state["spec_content"] = text
                    st.session_state["spec_version"] = st.session_state.get("spec_version", 0) + 1
                    st.toast("✅ 已讀取 Word 文件")
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ Word 讀取失敗：{e}")
            else:
                text = uploaded_file.read().decode('utf-8', errors='ignore')
                st.session_state["spec_content"] = text
                st.session_state["spec_version"] = st.session_state.get("spec_version", 0) + 1
                st.toast("✅ 已讀取文字檔")
                st.rerun()
    
    # 處理 pending_spec_content（從範本或搜尋結果套用）
    if "pending_spec_content" in st.session_state:
        st.session_state["spec_content"] = st.session_state["pending_spec_content"]
        st.session_state["spec_version"] = st.session_state.get("spec_version", 0) + 1
        del st.session_state["pending_spec_content"]
    
    # 取得目前的規格書內容
    current_content = st.session_state.get("spec_content", "")
    
    # 使用版本號作為 key 的一部分，當內容更新時強制重新渲染
    spec_version = st.session_state.get("spec_version", 0)
    editor_key = f"spec_editor_{spec_version}"
    
    # 使用兩欄佈局：左側為履約條款產生器，右側為規格書編輯區
    col_left, col_right = st.columns([1, 3])
    
    with col_left:
        st.markdown("##### 📝 履約條款產生器")
        
        # 取得步驟1設定的交貨天數和保固年數
        delivery = st.session_state.get("delivery_days", 30)
        warranty = st.session_state.get("warranty_years", 1)
        
        # 取得後續擴充和現場勘查設定
        need_expansion = st.session_state.get("need_expansion", "不需要") == "需要"
        expansion_desc = st.session_state.get("expansion_desc", "")
        need_site_visit = st.session_state.get("need_site_visit", "不需要") == "需要"
        site_contact = st.session_state.get("site_contact", "")
        site_phone = st.session_state.get("site_phone", "")
        
        st.caption(f"交貨天數：**{delivery}** 天")
        st.caption(f"保固年數：**{warranty}** 年")
        if need_expansion:
            st.caption("後續擴充：**需要** ✓")
        if need_site_visit:
            st.caption("現場勘查：**需要** ✓")
        st.caption("_(可在步驟1修改)_")
        
        # 產生履約條款文字
        clause_lines = [
            "【履約條款】",
            f"一、履約期限：決標日（或本校通知日）次日起 {delivery} 日曆天內完成交貨安裝測試。",
            f"二、保固期限：自全部完成履約並經驗收合格之次日起 {warranty} 年。",
            "三、交貨地點：本校指定地點。",
            "四、付款條件：驗收合格後一次付清。",
            "五、逾期罰則：每逾期1日，按契約價金千分之一計罰違約金。",
            "六、不得使用大陸廠牌資通訊產品。"
        ]
        
        # 加入後續擴充條款
        if need_expansion:
            expansion_text = "七、後續擴充：本案保留後續擴充權利，擴充金額不超過原契約金額50%。"
            if expansion_desc:
                expansion_text += f"（{expansion_desc}）"
            expansion_text += "【法源：採購法第22條第1項第7款】"
            clause_lines.append(expansion_text)
        
        # 加入現場勘查條款
        if need_site_visit:
            site_text = f"{'八' if need_expansion else '七'}、現場勘查：投標廠商應於投標前至現場勘查，勘查時間請事先聯繫。"
            if site_contact or site_phone:
                site_text += f"（聯絡人：{site_contact or '承辦人'}，電話：{site_phone or '待補'}）"
            clause_lines.append(site_text)
        
        clause_text = "\n".join(clause_lines)
        
        # 按鈕區
        if st.button("📋 產生條款", help="產生標準履約條款供複製", use_container_width=True):
            st.session_state["generated_clause"] = clause_text
            st.toast("✅ 已產生條款！")
        
        if st.button("📥 插入規格書", help="將條款插入到規格書（會替換提示文字）", use_container_width=True, type="primary"):
            import re
            current = st.session_state.get("spec_content", "")
            
            # 檢查是否有提示文字需要替換
            placeholder_pattern = r'\(※.*?插入規格書.*?\)'
            if re.search(placeholder_pattern, current):
                # 替換提示文字為履約條款
                new_content = re.sub(placeholder_pattern, '', current, count=1)
                new_content = new_content.rstrip() + "\n\n" + clause_text
                st.toast("✅ 已插入規格書！")
            else:
                # 檢查是否已有履約條款
                if "【履約條款】" in current:
                    # 替換舊的履約條款
                    new_content = re.sub(
                        r'【履約條款】.*?(?=\n\n|\Z)', 
                        clause_text, 
                        current, 
                        flags=re.DOTALL
                    )
                    st.toast("✅ 已更新履約條款！")
                else:
                    # 直接附加在末尾
                    new_content = current.rstrip() + "\n\n" + clause_text
                    st.toast("✅ 已插入規格書！")
            
            st.session_state["spec_content"] = new_content
            st.session_state["spec_version"] = st.session_state.get("spec_version", 0) + 1
            st.rerun()
        
        # 顯示產生的條款（供複製）
        if "generated_clause" in st.session_state:
            st.divider()
            st.code(st.session_state["generated_clause"], language=None)
    
    with col_right:
        # 規格書編輯區
        spec_content = st.text_area(
            "📝 規格書內容（可直接編輯）",
            value=current_content,
            height=400,
            key=editor_key
        )
        
        # 如果使用者編輯了內容，同步回 session_state
        if spec_content != current_content:
            st.session_state["spec_content"] = spec_content
        
        # 字數統計
        if spec_content:
            st.caption(f"📊 共 {len(spec_content)} 字")
    
    # ========== 共同供應契約附加採購區塊 ==========
    # 檢查是否使用補助款（適用共同供應契約）
    funding_source = st.session_state.get("funding_source", "校內款")
    is_subsidy = "補助" in funding_source or "教育部" in funding_source or "科技部" in funding_source or "國科會" in funding_source
    budget = st.session_state.get("budget", 0)
    
    if is_subsidy:
        st.divider()
        with st.expander("🛒 共同供應契約附加採購（選填）", expanded=False):
            # 法規說明
            st.markdown("""
            <div style='background: #dbeafe; border-radius: 12px; padding: 16px; margin-bottom: 16px;'>
                <div style='color: #1e40af; font-weight: 600;'>📜 共同供應契約實施辦法第6條第2項</div>
                <div style='color: #1e40af; margin-top: 8px; font-size: 0.9rem;'>
                    機關利用本契約辦理訂購，需附加採購本契約以外之標的者，<br>
                    應與訂購標的<b style='color: #dc2626;'>相關</b>，且附加採購金額<b style='color: #dc2626;'>不得逾</b>公告金額十分之一<b style='color: #dc2626;'>及</b>訂購標的之金額。
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # 附加採購注意事項
            st.markdown("""
            <div style='background: #ecfdf5; border: 2px solid #10b981; border-radius: 12px; padding: 16px; margin-bottom: 16px;'>
                <div style='color: #065f46; font-weight: 600;'>📋 附加採購相關配備項目注意事項：</div>
                <div style='color: #065f46; margin-top: 8px; font-size: 0.95rem;'>
                    1. 與契約產品<b>相關</b><br>
                    2. <b style='color: #dc2626;'>不得超過</b>新臺幣<b>15萬元</b><br>
                    3. <b style='color: #dc2626;'>不得大於</b>契約產品金額<br>
                    4. <b>先行議定</b>價格條件<br>
                    5. 須上網查察立約商是否為<b>拒絕往來廠商</b><br>
                    <span style='font-size: 0.85rem; color: #6b7280;'>
                    （按：倘為拒絕往來廠商僅無法承作附加採購，並不影響其得為供應契約產品之權利）
                    </span>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # 高架作業安裝費用說明
            st.markdown("""
            <div style='background: #e0e7ff; border: 2px solid #6366f1; border-radius: 12px; padding: 16px; margin-bottom: 16px;'>
                <div style='color: #4338ca; font-weight: 600;'>🏗️ 高架作業安裝費用說明</div>
                <div style='color: #4338ca; margin-top: 8px; font-size: 0.95rem;'>
                    施工高度如屬「<b>高架作業勞工保護措施標準</b>」第3條所定義之<b>高架作業</b>或施工現場遇有需<b style='color: #dc2626;'>活電(線)作業</b>者，其安裝費用<b>得由立約商與訂購機關另議</b>。<br><br>
                    <span style='background: #fef3c7; padding: 4px 8px; border-radius: 4px;'>
                    📏 依「高架作業勞工保護措施標準」第3條第2項第2款規定：<br>
                    於<b>室內作業場所</b>，施工高度在<b style='color: #dc2626;'>2公尺以上</b>時，屬高架作業者，<br>
                    該施工高度係以<b>勞工（即施工人員）站立位置</b>與<b>地板間</b>之<b style='color: #dc2626;'>垂直距離</b>計算，<br>
                    並非指產品安裝位置與地板間之距離。
                    </span>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # 重要提醒：金額計算方式
            st.markdown("""
            <div style='background: #fef3c7; border: 2px solid #f59e0b; border-radius: 12px; padding: 16px; margin-bottom: 16px;'>
                <div style='color: #92400e; font-weight: 600;'>⚠️ 金額計算注意</div>
                <div style='color: #92400e; margin-top: 8px; font-size: 0.95rem;'>
                    附加採購金額係指「<b>增加金額</b>」部分，<br>
                    <b style='color: #dc2626;'>非指</b>「增加金額」與「扣減金額」相抵後之淨額。
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # 適用範圍說明
            st.markdown("""
            <div style='background: #fee2e2; border: 2px solid #ef4444; border-radius: 12px; padding: 16px; margin-bottom: 16px;'>
                <div style='color: #991b1b; font-weight: 600;'>❌ 附加採購適用範圍限制</div>
                <div style='color: #991b1b; margin-top: 8px; font-size: 0.95rem;'>
                    <b>✅ 正確用法：</b>與共契主項產品<b>相關的配件或服務</b><br>
                    • 購買共契電腦 → 附加「安裝設定費」、「記憶體擴充」<br>
                    • 購買共契印表機 → 附加「碳粉匣」、「延長保固」<br><br>
                    <b>❌ 錯誤用法：</b><br>
                    • 共契只有 A 廠牌，想用附加採購買 B 廠牌 → <b>不可</b><br>
                    • 想買的主產品共契沒有，用附加採購辦理 → <b>不可</b>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # 冷氣機驗收提示（根據採購類別或規格書內容判斷）
            procurement_category = st.session_state.get("procurement_category", "")
            spec_text = st.session_state.get("spec_content", "")
            is_ac_purchase = "冷氣" in procurement_category or "空調" in procurement_category or \
                            "冷氣" in spec_text or "空調" in spec_text or "分離式" in spec_text or "變頻" in spec_text
            
            if is_ac_purchase:
                st.markdown("""
                <div style='background: #f0f9ff; border: 2px solid #0ea5e9; border-radius: 12px; padding: 16px; margin-bottom: 16px;'>
                    <div style='color: #0369a1; font-weight: 600;'>❄️ 冷氣機採購驗收注意事項</div>
                    <div style='color: #0369a1; margin-top: 8px; font-size: 0.95rem;'>
                        交貨驗收時，立約商需附下列<b>證明文件</b>：<br><br>
                        <b>1. 窗型冷氣、分離式箱機及變頻多聯空調系統</b>（冷氣能力 71kW 以下）：<br>
                        　• 應附經濟部標準檢驗局核發之「<b>商品驗證登錄書</b>」影本<br>
                        　• 或「<b>檢驗合格證明文件</b>」（國內產製商品合格證書/輸入商品合格證書）<br>
                        　• <b style='color: #dc2626;'>不得以「商品型式認可證書」替代</b><br><br>
                        <b>2. 型號確認</b>：證書所載型號須與契約標的之型號一致<br><br>
                        <b>3. 檢驗標識</b>：商品本體需貼有標檢局核發之檢驗標識，標識號碼應與證書一致
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                st.markdown("""
                <div style='background: #fef3c7; border: 2px solid #f59e0b; border-radius: 12px; padding: 16px; margin-bottom: 16px;'>
                    <div style='color: #92400e; font-weight: 600;'>⚠️【特別注意】變頻多聯式空調系統</div>
                    <div style='color: #92400e; margin-top: 8px; font-size: 0.95rem;'>
                        機關選購之「<b>室內機</b>」及「<b>室外機</b>」型號，<br>
                        應登錄於<b style='color: #dc2626;'>同一張</b>『商品驗證登錄書』或檢驗合格證明文件。<br><br>
                        驗收時請特別確認室內機與室外機是否登錄於同一張證書！
                    </div>
                </div>
                """, unsafe_allow_html=True)
            
            # 省水標章產品驗收提示（洗衣機、馬桶等）
            is_water_saving_product = "洗衣機" in procurement_category or "馬桶" in procurement_category or \
                                      "衛浴" in procurement_category or "便器" in procurement_category or \
                                      "洗衣機" in spec_text or "馬桶" in spec_text or "單槽" in spec_text or \
                                      "省水" in spec_text or "衛浴" in spec_text or "便器" in spec_text
            
            if is_water_saving_product:
                st.markdown("""
                <div style='background: #f0f9ff; border: 2px solid #0ea5e9; border-radius: 12px; padding: 16px; margin-bottom: 16px;'>
                    <div style='color: #0369a1; font-weight: 600;'>💧 省水標章產品驗收注意事項</div>
                    <div style='color: #0369a1; margin-top: 8px; font-size: 0.95rem;'>
                        自<b>107年4月1日</b>起，洗衣機及馬桶等產品屬經濟部公告應具<b>省水標章</b>之用水設備、衛生設備，產品於國內銷售應依「省水標章管理辦法」取得省水標章。<br><br>
                        <b>交貨驗收時，立約商需附：</b><br>
                        　• 經濟部核發之「<b>省水標章使用許可函</b>」影本<br>
                        　　（<b style='color: #dc2626;'>須在有效期間內</b>）<br>
                        　• 或列印公開於<b>經濟部水利署省水標章管理系統</b>之資料<br><br>
                        <b>驗收時請留意：</b><br>
                        　✓ 產品本體或其包裝是否標示<b>省水標章圖樣</b><br>
                        　✓ 省水標章使用許可是否仍在<b>有效期限內</b>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                st.markdown("""
                <div style='background: #ecfdf5; border: 2px solid #10b981; border-radius: 12px; padding: 12px; margin-bottom: 16px;'>
                    <div style='color: #065f46; font-size: 0.9rem;'>
                        🔗 <b>省水標章管理系統查詢</b>：<a href='https://www.wlb.gov.tw' target='_blank' style='color: #065f46;'>經濟部水利署省水標章資訊網</a>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            
            # 常用附加採購項目（可點選）
            st.markdown("**💡 常用附加採購項目（雙擊加入）：**")
            
            common_items = [
                "安裝及設定費",
                "運送費",
                "教育訓練費",
                "延長保固費",
                "軟體授權費",
                "耗材（碳粉/墨水匣）",
                "記憶體擴充",
                "硬碟升級",
                "螢幕支架",
                "網路線材",
                "轉接頭/轉接線",
                "防塵套/保護殼",
                "滑鼠/鍵盤",
                "UPS不斷電系統",
                "線材整理/配線",
            ]
            
            # 用多欄顯示常用項目按鈕
            cols = st.columns(5)
            for i, item in enumerate(common_items):
                with cols[i % 5]:
                    if st.button(f"➕ {item}", key=f"add_item_{i}", use_container_width=True):
                        current_additional = st.session_state.get("additional_purchase_items", "")
                        if current_additional:
                            st.session_state["additional_purchase_items"] = current_additional + "\n" + item
                        else:
                            st.session_state["additional_purchase_items"] = item
                        st.rerun()
            
            st.markdown("---")
            
            # 附加採購項目輸入
            col_add1, col_add2 = st.columns([3, 1])
            with col_add1:
                additional_items = st.text_area(
                    "附加採購項目",
                    value=st.session_state.get("additional_purchase_items", ""),
                    height=100,
                    placeholder="請輸入附加採購項目，每行一項\n例如：\n安裝及設定費\n教育訓練費（4小時）",
                    key="additional_purchase_items"
                )
            
            with col_add2:
                additional_amount = st.number_input(
                    "附加採購金額",
                    min_value=0,
                    max_value=1500000,
                    value=st.session_state.get("additional_purchase_amount", 0),
                    step=1000,
                    key="additional_purchase_amount",
                    help="附加採購總金額"
                )
            
            # 附加採購金額檢核
            if additional_amount > 0:
                max_additional = min(150000, budget)  # 不得逾15萬及訂購標的金額
                
                if additional_amount > 150000:
                    st.markdown(f"""
                    <div style='background: #fee2e2; border: 2px solid #ef4444; border-radius: 12px; padding: 16px; margin-top: 12px;'>
                        <div style='color: #991b1b; font-weight: 600;'>🚫 附加採購金額超過 15 萬元</div>
                        <div style='color: #991b1b; margin-top: 8px;'>
                            附加採購金額 <b>{additional_amount:,}</b> 元，已超過公告金額十分之一（15萬元）。<br>
                            依《共同供應契約實施辦法》第6條第2項規定：<br>
                            「附加採購金額如逾新臺幣15萬元而未達150萬元者，訂購機關應<b>自行依法辦理招標</b>，
                            不得併本共同供應契約項目逕以電子訂購方式辦理採購。」
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                elif additional_amount > budget:
                    st.markdown(f"""
                    <div style='background: #fee2e2; border: 2px solid #ef4444; border-radius: 12px; padding: 16px; margin-top: 12px;'>
                        <div style='color: #991b1b; font-weight: 600;'>🚫 附加採購金額超過訂購標的金額</div>
                        <div style='color: #991b1b; margin-top: 8px;'>
                            附加採購金額 <b>{additional_amount:,}</b> 元，已超過訂購標的金額 <b>{budget:,}</b> 元。<br>
                            依《共同供應契約實施辦法》第6條第2項規定，附加採購金額不得逾訂購標的之金額。
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div style='background: #d1fae5; border: 2px solid #10b981; border-radius: 12px; padding: 16px; margin-top: 12px;'>
                        <div style='color: #065f46; font-weight: 600;'>✅ 附加採購金額符合規定</div>
                        <div style='color: #065f46; margin-top: 8px;'>
                            附加採購金額 <b>{additional_amount:,}</b> 元<br>
                            • 未超過公告金額十分之一（15萬元）✓<br>
                            • 未超過訂購標的金額（{budget:,}元）✓<br>
                            可於訂購單上另行加註，併電子訂購方式辦理。
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                
                # 計算總金額
                total_amount = budget + additional_amount
                st.info(f"📊 採購總金額：訂購標的 {budget:,} 元 + 附加採購 {additional_amount:,} 元 = **{total_amount:,} 元**")
            
            # 單項訂購金額超過15萬元，擇定廠商理由為必填
            st.markdown("---")
            if budget > 150000:
                st.markdown("""
                <div style='background: #fef3c7; border: 2px solid #f59e0b; border-radius: 12px; padding: 12px; margin-bottom: 12px;'>
                    <div style='color: #92400e; font-weight: 600;'>⚠️ 單項訂購金額超過 15 萬元，「擇定廠商理由」為必填</div>
                </div>
                """, unsafe_allow_html=True)
                
                vendor_selection_reason = st.text_area(
                    "擇定廠商理由 *",
                    value=st.session_state.get("vendor_selection_reason", ""),
                    height=100,
                    placeholder="請說明擇定該廠商之理由，例如：\n1. 該廠商報價最低\n2. 該廠商提供較佳的保固條件\n3. 該廠商有相關實績經驗",
                    key="vendor_selection_reason",
                    help="單項訂購金額超過15萬元時必填"
                )
                
                if not vendor_selection_reason.strip():
                    st.error("⛔ 請填寫擇定廠商理由")
            else:
                vendor_selection_reason = st.text_area(
                    "擇定廠商理由（選填）",
                    value=st.session_state.get("vendor_selection_reason", ""),
                    height=80,
                    placeholder="如有特定擇定理由可於此說明",
                    key="vendor_selection_reason",
                    help="單項訂購金額15萬元以下為選填"
                )
    
    return bool(spec_content.strip())


def _sync_spec_content():
    """同步編輯區內容到 session_state"""
    if "spec_content_editor" in st.session_state:
        st.session_state["spec_content"] = st.session_state["spec_content_editor"]


def render_step3_review_generate():
    """步驟3：審查與產生文件 - 遊戲化任務"""
    
    spec_content = st.session_state.get("spec_content", "")
    result = st.session_state.get("audit_result")
    
    # 任務卡片
    if result:
        score = result.score
        if score >= 90:
            rank = "🏆 完美"
            rank_color = "#10b981"
        elif score >= 70:
            rank = "⭐ 優良"
            rank_color = "#3b82f6"
        elif score >= 50:
            rank = "📝 及格"
            rank_color = "#f59e0b"
        else:
            rank = "⚠️ 待改善"
            rank_color = "#ef4444"
        
        st.markdown(f"""
        <div class='quest-card completed'>
            <div class='quest-title'>🎉 任務三：審查完成！</div>
            <div class='quest-desc'>規格書已通過 AI 審查，評等：<span style='color: {rank_color}; font-weight: 700;'>{rank}</span></div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class='quest-card'>
            <div class='quest-title'>🔍 任務三：AI 智慧審查</div>
            <div class='quest-desc'>{'點擊「開始審查」啟動 AI 檢核' if spec_content else '請先完成任務二'}</div>
        </div>
        """, unsafe_allow_html=True)
    
    if not spec_content:
        st.markdown("""
        <div style='background: white; border-radius: 16px; padding: 40px; text-align: center;'>
            <div style='font-size: 3rem; margin-bottom: 16px;'>🔒</div>
            <div style='font-size: 1.1rem; color: #6b7280;'>請先完成任務二，輸入規格書內容</div>
            <div style='font-size: 0.9rem; color: #9ca3af; margin-top: 8px;'>任務解鎖條件：規格書內容不可為空</div>
        </div>
        """, unsafe_allow_html=True)
        return
    
    # 操作按鈕 - 遊戲化
    col_btn1, col_btn2, col_btn3 = st.columns(3)
    
    with col_btn1:
        analyze_btn = st.button("🎮 開始審查", type="primary", use_container_width=True, 
                                 help="啟動 AI 智慧審查")
    
    with col_btn2:
        generate_all_btn = st.button("📦 產生文件包", type="secondary", use_container_width=True,
                                      help="一鍵產生所有文件")
    
    with col_btn3:
        clear_btn = st.button("🔄 重新開始", use_container_width=True,
                              help="清除所有資料，重新開始")
    
    if clear_btn:
        for key in ["spec_content", "audit_result", "generated_contract", "generated_requisition"]:
            if key in st.session_state:
                del st.session_state[key]
        st.rerun()
    
    # 執行審查 - 加入動畫效果
    if analyze_btn:
        # 檢查預算是否為0
        budget = st.session_state.get("budget", 0)
        if budget == 0:
            st.error("⛔ 無法審查：預算金額不可為 0，請先至「任務一」填寫正確的預算金額")
        else:
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            steps = [
                ("🔍 掃描規格書內容...", 20),
                ("🛡️ 檢查資安黑名單...", 40),
                ("⚖️ 比對採購法規...", 60),
                ("💰 核算金額門檻...", 80),
                ("📊 計算評分...", 100),
            ]
            
            import time
            for text, progress in steps:
                status_text.markdown(f"<div style='text-align: center; color: #6b7280;'>{text}</div>", 
                                    unsafe_allow_html=True)
                progress_bar.progress(progress)
                time.sleep(0.3)
            
            funding_source = st.session_state.get("funding_source", "校內款")
            delivery_days = st.session_state.get("delivery_days", 30)
            delivery_type = st.session_state.get("delivery_type", "日曆天")
            
            analyzer = ProcurementAnalyzer(
                budget=budget, 
                custom_keywords="", 
                funding_source=funding_source,
                delivery_days=delivery_days,
                delivery_type=delivery_type
            )
            result = analyzer.analyze(spec_content)
            
            st.session_state["audit_result"] = result
            
            progress_bar.empty()
            status_text.empty()
            
            # 顯示成就解鎖
            score = result.score
            if score >= 90:
                st.balloons()
                st.success("🏆 成就解鎖：完美規格書！獲得金牌認證")
            elif score >= 70:
                st.success("⭐ 成就解鎖：優良規格書！")
            
            st.rerun()
    
    # 產生全部文件
    if generate_all_btn:
        with st.spinner("📄 產生文件中..."):
            _generate_all_documents()
            st.toast("✅ 所有文件已產生！")
            st.rerun()
    
    # 顯示審查結果 - 遊戲化
    if "audit_result" in st.session_state:
        result = st.session_state["audit_result"]
        
        st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)
        
        # 分數顯示 - 遊戲化大型顯示
        col_score, col_stats = st.columns([1, 2])
        
        with col_score:
            # 根據分數決定等級和顏色
            score = result.score
            if score >= 90:
                rank = "S"
                rank_name = "完美"
                color1, color2 = "#fbbf24", "#f59e0b"
                emoji = "👑"
            elif score >= 80:
                rank = "A"
                rank_name = "優秀"
                color1, color2 = "#10b981", "#059669"
                emoji = "🏆"
            elif score >= 70:
                rank = "B"
                rank_name = "良好"
                color1, color2 = "#3b82f6", "#2563eb"
                emoji = "⭐"
            elif score >= 60:
                rank = "C"
                rank_name = "及格"
                color1, color2 = "#f59e0b", "#d97706"
                emoji = "📝"
            else:
                rank = "D"
                rank_name = "待改善"
                color1, color2 = "#ef4444", "#dc2626"
                emoji = "⚠️"
            
            st.markdown(f"""
            <div class='score-display' style='background: linear-gradient(135deg, {color1} 0%, {color2} 100%);'>
                <div style='font-size: 1rem; opacity: 0.9;'>審查評分</div>
                <div class='score-number'>{score}</div>
                <div class='score-rank'>{emoji} {rank} 級 - {rank_name}</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col_stats:
            # 統計卡片
            st.markdown("""
            <div style='display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px;'>
            """, unsafe_allow_html=True)
            
            stats_col1, stats_col2 = st.columns(2)
            
            with stats_col1:
                st.markdown(f"""
                <div class='stat-card' style='border-left: 4px solid #ef4444;'>
                    <div class='stat-number' style='-webkit-text-fill-color: #ef4444;'>{result.critical_count}</div>
                    <div class='stat-label'>🔴 嚴重問題</div>
                </div>
                """, unsafe_allow_html=True)
                
                st.markdown(f"""
                <div class='stat-card' style='border-left: 4px solid #3b82f6; margin-top: 12px;'>
                    <div class='stat-number' style='-webkit-text-fill-color: #3b82f6;'>{result.medium_count}</div>
                    <div class='stat-label'>🔵 一般問題</div>
                </div>
                """, unsafe_allow_html=True)
            
            with stats_col2:
                st.markdown(f"""
                <div class='stat-card' style='border-left: 4px solid #f59e0b;'>
                    <div class='stat-number' style='-webkit-text-fill-color: #f59e0b;'>{result.high_count}</div>
                    <div class='stat-label'>🟠 高風險</div>
                </div>
                """, unsafe_allow_html=True)
                
                st.markdown(f"""
                <div class='stat-card' style='border-left: 4px solid #10b981; margin-top: 12px;'>
                    <div class='stat-number' style='-webkit-text-fill-color: #10b981;'>{result.low_count}</div>
                    <div class='stat-label'>🟢 建議事項</div>
                </div>
                """, unsafe_allow_html=True)
        
        st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)
        
        # 問題清單 - 遊戲化
        if result.issues:
            st.markdown("""
            <div style='background: white; border-radius: 16px; padding: 20px; margin-bottom: 16px;'>
                <h3 style='margin: 0 0 16px 0; display: flex; align-items: center; gap: 8px;'>
                    📋 檢核報告
                    <span style='font-size: 0.8rem; color: #6b7280; font-weight: 400;'>點擊展開詳情</span>
                </h3>
            </div>
            """, unsafe_allow_html=True)
            
            for issue in result.issues:
                severity_styles = {
                    Severity.CRITICAL: ("issue-critical", "🔴", "#ef4444"),
                    Severity.HIGH: ("issue-high", "🟠", "#f59e0b"), 
                    Severity.MEDIUM: ("issue-medium", "🔵", "#3b82f6"),
                    Severity.LOW: ("issue-low", "🟢", "#10b981"),
                    Severity.INFO: ("issue-low", "ℹ️", "#6b7280")
                }
                style_class, icon, color = severity_styles.get(issue.severity, ("", "⚪", "#6b7280"))
                
                with st.expander(f"{icon} {issue.content}"):
                    st.markdown(f"""
                    <div style='padding: 8px 0;'>
                        <div style='display: flex; gap: 16px; margin-bottom: 12px;'>
                            <span style='background: {color}20; color: {color}; padding: 4px 12px; border-radius: 20px; font-size: 0.85rem;'>
                                {issue.category}
                            </span>
                            {f"<span style='background: #e5e7eb; padding: 4px 12px; border-radius: 20px; font-size: 0.85rem;'>{issue.rule_id}</span>" if issue.rule_id else ""}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    st.markdown(f"**💡 建議：** {issue.suggestion}")
                    if issue.legal_basis:
                        st.write(f"**法規依據：** {issue.legal_basis}")
                    if issue.keywords:
                        st.write(f"**相關關鍵字：** {', '.join(issue.keywords)}")
    
    # 文件下載區 - 遊戲化
    st.markdown("""
    <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 16px; padding: 20px; margin: 24px 0 16px 0;'>
        <h3 style='color: white; margin: 0; display: flex; align-items: center; gap: 8px;'>
            🎁 獎勵寶箱 - 下載文件
        </h3>
        <p style='color: rgba(255,255,255,0.8); margin: 8px 0 0 0; font-size: 0.9rem;'>完成審查後可領取所有文件</p>
    </div>
    """, unsafe_allow_html=True)
    
    col_d1, col_d2, col_d3, col_d4 = st.columns(4)
    
    with col_d1:
        if "audit_result" in st.session_state:
            # 審查報告
            report_docx = AuditReportGenerator.generate(
                spec_content, 
                st.session_state["audit_result"]
            )
            st.download_button(
                "📄 審查報告",
                data=report_docx,
                file_name=f"審查報告_{datetime.now().strftime('%Y%m%d_%H%M')}.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True
            )
        else:
            st.button("🔒 審查報告", disabled=True, use_container_width=True)
            st.caption("完成審查解鎖")
    
    with col_d2:
        # 規格書
        if spec_content:
            case_info = _get_case_info()
            result = st.session_state.get("audit_result")
            required_docs, doc_other_text = _get_required_documents()
            spec_docx = SpecificationDocGenerator.generate(
                spec_content, case_info, result,
                required_documents=required_docs,
                doc_other_text=doc_other_text
            )
            st.download_button(
                "📋 規格書",
                data=spec_docx,
                file_name=f"採購規格書_{datetime.now().strftime('%Y%m%d_%H%M')}.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True
            )
        else:
            st.button("📋 規格書", disabled=True, use_container_width=True)
    
    with col_d3:
        # 請購說明單
        if "generated_requisition" in st.session_state:
            st.download_button(
                "📝 請購說明單",
                data=st.session_state["generated_requisition"],
                file_name=f"請購說明單_{datetime.now().strftime('%Y%m%d_%H%M')}.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True
            )
        else:
            if st.button("📝 請購說明單", use_container_width=True):
                _generate_requisition()
                st.rerun()
    
    with col_d4:
        # 契約書
        if "generated_contract" in st.session_state:
            st.download_button(
                "📄 契約書",
                data=st.session_state["generated_contract"],
                file_name=f"採購契約書_{datetime.now().strftime('%Y%m%d_%H%M')}.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True
            )
        else:
            if st.button("📄 契約書", use_container_width=True):
                _generate_contract()
                st.rerun()


def _clean_template_content(content: str) -> str:
    """清理範本內容：移除數量和廠商應提供文件
    
    避免與系統產生的內容重複
    """
    import re
    
    lines = content.split('\n')
    cleaned_lines = []
    skip_section = False
    
    # 需要移除的段落標題關鍵字
    skip_section_keywords = [
        "廠商應提供", "應提供文件", "交付文件", "應檢附文件",
        "應備文件", "繳交文件", "提供文件"
    ]
    
    # 需要移除的整行關鍵字（數量相關）
    quantity_patterns = [
        r'^[一二三四五六七八九十\d]+[、.．]\s*數\s*量[：:]\s*',
        r'^二、數量：',
        r'^數量：',
        r'^\s*數\s*量\s*[：:]\s*\d+',
    ]
    
    for line in lines:
        stripped = line.strip()
        
        # 檢查是否進入需要跳過的段落
        for keyword in skip_section_keywords:
            if keyword in stripped:
                # 檢查是否為段落標題（以數字或中文數字開頭）
                if re.match(r'^[一二三四五六七八九十\d]+[、.．]', stripped) or \
                   re.match(r'^\([一二三四五六七八九十\d]+\)', stripped):
                    skip_section = True
                    break
        
        # 如果在跳過段落中，檢查是否遇到新段落
        if skip_section:
            # 遇到新的主要段落標題則結束跳過
            if re.match(r'^[一二三四五六七八九十]+[、.．]', stripped) and \
               not any(kw in stripped for kw in skip_section_keywords):
                skip_section = False
            else:
                continue
        
        # 檢查是否為數量行
        is_quantity_line = False
        for pattern in quantity_patterns:
            if re.match(pattern, stripped):
                is_quantity_line = True
                break
        
        if is_quantity_line:
            continue
        
        # 檢查是否為單獨的數量描述（如 "10 組"、"20 台"）
        if re.match(r'^\d+\s*(組|台|套|個|件|批|式|只|支|張|本|份|箱|包|瓶|罐|盒|袋|桶|公斤|公升|公尺|才|坪|平方公尺)$', stripped):
            continue
        
        cleaned_lines.append(line)
    
    # 移除多餘的空行
    result = '\n'.join(cleaned_lines)
    result = re.sub(r'\n{3,}', '\n\n', result)
    
    return result.strip()


def _get_case_info() -> CaseInfo:
    """取得採購案資訊"""
    return CaseInfo(
        case_number=st.session_state.get("case_number", ""),
        case_name=st.session_state.get("case_name", ""),
        department=st.session_state.get("delivery_location", ""),
        contact_phone=st.session_state.get("unit_phone", ""),
        delivery_days=str(st.session_state.get("delivery_days", 30)),
        warranty_years=str(st.session_state.get("warranty_years", 1)),
        requesting_unit=st.session_state.get("requesting_unit", ""),
        requester_name=st.session_state.get("requester_name", ""),
        unit_supervisor=st.session_state.get("unit_supervisor", ""),
        unit_phone=st.session_state.get("unit_phone", "")
    )


def _get_required_documents():
    """取得廠商應提供文件清單"""
    required_docs = []
    
    if st.session_state.get("doc_factory_cert"):
        required_docs.append("出廠證明")
    if st.session_state.get("doc_origin_cert"):
        required_docs.append("產地證明")
    if st.session_state.get("doc_warranty_cert"):
        required_docs.append("原廠保證書")
    if st.session_state.get("doc_auth_cert"):
        required_docs.append("原廠授權書")
    if st.session_state.get("doc_compliance_cert"):
        required_docs.append("合格證明")
    if st.session_state.get("doc_inspection"):
        required_docs.append("檢驗報告")
    if st.session_state.get("doc_calibration"):
        required_docs.append("校正報告")
    if st.session_state.get("doc_test_record"):
        required_docs.append("測試紀錄")
    if st.session_state.get("doc_safety_cert"):
        required_docs.append("安全認證(如BSMI)")
    if st.session_state.get("doc_env_cert"):
        required_docs.append("環保標章/節能標章")
    if st.session_state.get("doc_warranty_book"):
        required_docs.append("保固書")
    if st.session_state.get("doc_manual"):
        required_docs.append("使用手冊(中文)")
    if st.session_state.get("doc_quick_guide"):
        required_docs.append("快速安裝指南")
    if st.session_state.get("doc_driver_cd"):
        required_docs.append("驅動程式光碟/下載")
    if st.session_state.get("doc_training"):
        required_docs.append("教育訓練文件")
    
    # 其他文件
    doc_other_text = ""
    if st.session_state.get("doc_other_enabled") and st.session_state.get("doc_other_text"):
        doc_other_text = st.session_state.get("doc_other_text", "")
    
    return required_docs, doc_other_text


def _generate_all_documents():
    """產生所有文件"""
    _generate_requisition()
    _generate_contract()


def _generate_requisition():
    """產生請購說明單"""
    # 收集廠商資格
    vendor_quals = []
    if st.session_state.get("qual_registration"):
        vendor_quals.append("廠商登記或設立之證明")
    if st.session_state.get("qual_company"):
        vendor_quals.append("具公司登記")
    if st.session_state.get("qual_business"):
        vendor_quals.append("具商業登記")
    if st.session_state.get("qual_credit"):
        vendor_quals.append("廠商信用之證明")
    if st.session_state.get("qual_tax"):
        vendor_quals.append("廠商納稅之證明")
    if st.session_state.get("qual_capability"):
        vendor_quals.append("具有製造、供應或承做能力之證明")
    if st.session_state.get("qual_skill"):
        vendor_quals.append("具有專門技能之證明")
    if st.session_state.get("qual_service"):
        vendor_quals.append("具有維修、維護或售後服務能力之證明")
    if st.session_state.get("business_type"):
        vendor_quals.append(f"營業項目：{st.session_state.get('business_type')}")
    
    # 收集廠商應提供文件（使用輔助函數）
    required_docs, doc_other_text = _get_required_documents()
    
    form_data = {
        "case_number": st.session_state.get("case_number", ""),
        "case_name": st.session_state.get("case_name", ""),
        "delivery_location": st.session_state.get("delivery_location", ""),
        "requirement_desc": st.session_state.get("requirement_desc", "詳如規格書"),
        "delivery_days": str(st.session_state.get("delivery_days", 30)),
        "delivery_type": st.session_state.get("delivery_type", "日曆天"),
        "warranty_years": str(st.session_state.get("warranty_years", 1)),
        "vendor_qualifications": vendor_quals,
        "required_documents": required_docs,
        "doc_other_text": doc_other_text,
        "need_expansion": st.session_state.get("need_expansion", "不需要") == "需要",
        "expansion_desc": st.session_state.get("expansion_desc", ""),
        "need_site_visit": st.session_state.get("need_site_visit", "不需要") == "需要",
        "site_contact": st.session_state.get("site_contact", ""),
        "site_phone": st.session_state.get("site_phone", ""),
        "bid_bond_percent": str(st.session_state.get("bid_bond_percent", 5)),
        "performance_bond_percent": str(st.session_state.get("performance_bond_percent", 10)) if st.session_state.get("need_performance_bond") == "需繳納" else "",
        "no_bond_reason": "未達公告金額" if st.session_state.get("need_performance_bond") != "需繳納" else "",
        "warranty_bond_percent": str(st.session_state.get("warranty_bond_percent", 3)),
        # 請購單位資訊
        "requesting_unit": st.session_state.get("requesting_unit", ""),
        "requester_name": st.session_state.get("requester_name", ""),
        "unit_supervisor": st.session_state.get("unit_supervisor", ""),
        "unit_phone": st.session_state.get("unit_phone", ""),
        "requester_phone": st.session_state.get("requester_phone", ""),
        "applicant_name": st.session_state.get("requester_name", ""),
        "supervisor_name": st.session_state.get("unit_supervisor", ""),
        # 其他
        "budget": st.session_state.get("budget", 0),
        "funding_source": st.session_state.get("funding_source", "校內款"),
        "procurement_category": st.session_state.get("procurement_category", ""),
    }
    
    docx_bytes = RequisitionFormGenerator.generate(form_data)
    st.session_state["generated_requisition"] = docx_bytes


def _generate_contract():
    """產生契約書"""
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
    
    procurement_category = st.session_state.get("procurement_category", "")
    contract_type = category_mapping.get(procurement_category, "財物")
    
    # 收集完整案件資訊
    budget = st.session_state.get("budget", 0)
    case_info = {
        "case_name": st.session_state.get("case_name", ""),
        "case_number": st.session_state.get("case_number", ""),
        "budget": budget,
        "delivery_days": str(st.session_state.get("delivery_days", 30)),
        "warranty_years": str(st.session_state.get("warranty_years", 1)),
        "delivery_location": st.session_state.get("delivery_location", ""),
        "requesting_unit": st.session_state.get("requesting_unit", ""),
        "requester_name": st.session_state.get("requester_name", ""),
        "unit_supervisor": st.session_state.get("unit_supervisor", ""),
    }
    
    # 根據採購類別選擇對應的契約範本
    # 工程：工程採購契約範本 (114.12.30)
    # 財物：財物採購契約範本 (114.12.30)
    # 勞務：勞務採購契約範本 (114.12.31)
    # 資訊：資訊服務採購契約範本 (113.12.26)
    try:
        if contract_type == "工程":
            # 工程採購使用工程契約範本
            from templates.contract_template_engineering import EngineeringContractTemplate114
            options = {
                "payment_method": "actual",  # 工程通常依實作數量結算
                "has_estimate_payment": True,
                "estimate_retention_percent": 5,
                "has_performance_bond": budget >= 1500000,
                "performance_bond_percent": 10 if budget >= 1500000 else 0,
                "warranty_bond_percent": 3 if budget >= 150000 else 0,
                "delay_penalty_rate": 1,
                "delay_penalty_max": 20,
                "work_days": True,  # 工程通常用工作天
            }
            contract_text = EngineeringContractTemplate114.get_full_contract(case_info, options)
        elif contract_type == "勞務":
            # 勞務採購使用勞務契約範本
            from templates.contract_template_service import ServiceContractTemplate114
            options = {
                "payment_method": "total",
                "has_dispatch_workers": True,  # 預設有派駐勞工
                "has_performance_bond": budget >= 1500000,
                "performance_bond_percent": 10 if budget >= 1500000 else 0,
                "warranty_bond_percent": 0,  # 勞務通常無保固保證金
                "delay_penalty_rate": 1,
                "delay_penalty_max": 20,
                "calendar_days": True,
            }
            contract_text = ServiceContractTemplate114.get_full_contract(case_info, options)
        elif contract_type == "資訊":
            # 資訊採購使用資訊服務契約範本
            from templates.contract_template_it_service import ITServiceContractTemplate113
            options = {
                "payment_method": "total",
                "service_type": "development",  # 預設為系統開發
                "has_performance_bond": budget >= 1500000,
                "performance_bond_percent": 10 if budget >= 1500000 else 0,
                "warranty_years": 1,
                "warranty_bond_percent": 5 if budget >= 150000 else 0,
                "delay_penalty_rate": 1,
                "delay_penalty_max": 20,
                "calendar_days": True,
                "has_sla": True,  # 服務水準協議
            }
            contract_text = ITServiceContractTemplate113.get_full_contract(case_info, options)
        else:
            # 財物採購使用財物契約範本
            from templates.contract_template_114 import ContractTemplate114
            options = {
                "payment_method": "total",
                "has_performance_bond": budget >= 1500000,
                "performance_bond_percent": 10 if budget >= 1500000 else 0,
                "warranty_bond_percent": 3 if budget >= 150000 else 0,
                "delay_penalty_rate": 1,
                "delay_penalty_max": 20,
                "calendar_days": True,
            }
            contract_text = ContractTemplate114.get_full_contract(case_info, options)
    except ImportError as e:
        # 如果新範本不存在，使用舊版
        contract_text = ContractGenerator.generate(
            category=contract_type,
            case_info=case_info,
            spec_content=st.session_state.get("spec_content", ""),
            funding_source=st.session_state.get("funding_source", "校內款")
        )
    
    # 轉換為 docx
    from docx import Document
    from docx.shared import Pt, Cm
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    import io
    
    doc = Document()
    
    # 設定頁面邊距
    for section in doc.sections:
        section.top_margin = Cm(2.5)
        section.bottom_margin = Cm(2)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(2)
    
    # 設定預設字型
    style = doc.styles['Normal']
    style.font.name = 'Times New Roman'
    style.font.size = Pt(12)
    style._element.rPr.rFonts.set(qn('w:eastAsia'), '標楷體')
    
    for line in contract_text.split('\n'):
        if line.startswith('═'):
            continue
        
        para = doc.add_paragraph()
        
        # 標題（置中、粗體、大字）
        if '財物採購契約' in line and '範本' not in line:
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = para.add_run(line.strip())
            run.bold = True
            run.font.size = Pt(18)
        # 版本說明
        elif '114' in line and '版本' in line:
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = para.add_run(line.strip())
            run.font.size = Pt(10)
        # 條款標題
        elif line.startswith('第') and '條' in line and '　' in line:
            run = para.add_run(line)
            run.bold = True
            run.font.size = Pt(14)
        # 款次 (一)(二)(三)
        elif line.startswith('(') and ')' in line[:5]:
            run = para.add_run(line)
            run.font.size = Pt(12)
        # 項次 1. 2. 3.
        elif line.strip() and line.strip()[0].isdigit() and '.' in line[:3]:
            run = para.add_run(line)
            run.font.size = Pt(12)
        # 勾選項目
        elif line.strip().startswith('■') or line.strip().startswith('□'):
            run = para.add_run(line)
            run.font.size = Pt(11)
        # 立契約書人
        elif '立契約書人' in line:
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = para.add_run(line.strip())
            run.bold = True
            run.font.size = Pt(14)
        # 日期
        elif '中　華　民　國' in line or '中華民國' in line:
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = para.add_run(line.strip())
            run.font.size = Pt(12)
        # 一般內容
        else:
            run = para.add_run(line)
            run.font.size = Pt(12)
        
        run.font.name = '標楷體'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '標楷體')
    
    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    st.session_state["generated_contract"] = buffer.getvalue()


def main():
    """主程式"""
    init_page()
    render_header()
    
    # 使用 tabs 來組織步驟
    tab1, tab2, tab3 = st.tabs([
        "📝 步驟1：基本資料", 
        "📄 步驟2：規格書內容", 
        "🔍 步驟3：審查與產出"
    ])
    
    with tab1:
        step1_ok = render_step1_basic_info()
        if step1_ok:
            st.success("✅ 基本資料已填寫完成，請切換到「步驟2」")
        else:
            st.warning("⚠️ 請填寫所有必填欄位（標示 * 者）")
    
    with tab2:
        step2_ok = render_step2_spec_content()
        if step2_ok:
            st.success("✅ 規格書內容已填寫，請切換到「步驟3」進行審查")
        else:
            st.info("💡 請輸入規格書內容、上傳檔案或套用範本")
    
    with tab3:
        render_step3_review_generate()


if __name__ == "__main__":
    main()
