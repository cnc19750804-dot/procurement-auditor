"""
請購說明單填寫頁面
==================
15萬元以上請購案申請單位說明單填寫介面
"""

import streamlit as st
from datetime import datetime
from typing import Dict, Any, Optional
from generators.requisition_generator import RequisitionFormGenerator


def render_requisition_form_page():
    """渲染請購說明單填寫頁面"""
    
    st.header("📋 15萬元以上請購案申請單位說明單")
    
    # 資料連動提示
    has_linked_data = st.session_state.get("req_case_name", "") != ""
    if has_linked_data:
        st.success("✅ 已從規格書審查頁面帶入採購資訊")
    
    # 返回規格書審查按鈕
    col_back, col_spacer = st.columns([1, 4])
    with col_back:
        if st.button("⬅️ 返回規格書審查", type="secondary"):
            # 同步資料回規格書審查頁面
            if st.session_state.get("req_case_name"):
                st.session_state["case_name"] = st.session_state.get("req_case_name", "")
            if st.session_state.get("req_case_number"):
                st.session_state["case_number"] = st.session_state.get("req_case_number", "")
            if st.session_state.get("req_delivery_days"):
                st.session_state["delivery_days"] = str(st.session_state.get("req_delivery_days", 30))
            
            # 處理保固年數
            warranty_option = st.session_state.get("req_warranty_option", "保固1年")
            if warranty_option == "其他（自訂）":
                st.session_state["warranty_years"] = str(st.session_state.get("req_warranty_years_custom", 1))
            else:
                st.session_state["warranty_years"] = warranty_option.replace("保固", "").replace("年", "")
            
            st.session_state["page_selector"] = "📝 規格書審查"
            st.rerun()
    
    st.divider()
    
    # 說明區
    with st.expander("📖 填寫說明與注意事項", expanded=False):
        st.markdown("""
        **【表單用途】**
        - 此表單適用於壹拾伍萬元（含）以上之請購案
        - 請款動支申請單附件：請上傳各請購單位承辦人及請購單位主管完成用印+日期之掃瞄檔
        - 請確認規格書內容，以利填寫政府採購網回報填寫採購案決標內容
        
        **【填寫原則】**
        - 本案規格由請購人或計畫主持人設計規劃
        - 規格內容係依政府採購法第26條製定
        - 在目的及效果上均不得限制競爭
        """)
    
    # 主要表單
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # ===== 基本資訊 =====
        st.subheader("📌 基本資訊")
        
        case_number = st.text_input(
            "採購案號",
            value=st.session_state.get("req_case_number", ""),
            help="請款動支決行後可於採購簽呈意見中得知採購案號，再請協助填上案號",
            key="req_case_number"
        )
        
        case_name = st.text_input(
            "採購名稱 *",
            value=st.session_state.get("req_case_name", st.session_state.get("case_name", "")),
            help="請填寫研發處專責會議通過之「名稱」",
            key="req_case_name"
        )
        if not case_name:
            st.caption("⚠️ 請填寫研發處專責會議通過之「名稱」")
        
        delivery_location = st.text_input(
            "交貨地點 *",
            value=st.session_state.get("req_delivery_location", ""),
            help="請敘明辦公室、教室、專業教室名稱及代號",
            placeholder="例如：資訊中心 A401 電腦教室",
            key="req_delivery_location"
        )
        if not delivery_location:
            st.caption("⚠️ 請敘明辦公室、教室、專業教室名稱及代號")
        
        requirement_desc = st.text_area(
            "需求說明 *",
            value=st.session_state.get("req_requirement_desc", ""),
            help="請填寫研發處專責會議通過之需求說明",
            height=100,
            key="req_requirement_desc"
        )
        if not requirement_desc:
            st.caption("⚠️ 請填寫研發處專責會議通過之需求說明")
        
        st.divider()
        
        # ===== 履約條件 =====
        st.subheader("📅 履約條件")
        
        col_d1, col_d2, col_d3 = st.columns([2, 1, 1])
        with col_d1:
            delivery_days = st.number_input(
                "交貨（工）期 *",
                min_value=1,
                max_value=365,
                value=int(st.session_state.get("req_delivery_days", st.session_state.get("delivery_days", 30))),
                help="自決標日起（含當天）",
                key="req_delivery_days"
            )
        with col_d2:
            delivery_type = st.selectbox(
                "計算方式",
                options=["日曆天", "工作天"],
                index=0 if st.session_state.get("req_delivery_type", "日曆天") == "日曆天" else 1,
                key="req_delivery_type"
            )
        with col_d3:
            st.markdown("<br>", unsafe_allow_html=True)
            st.info(f"共 {delivery_days} {delivery_type}")
        
        # 工期說明
        with st.expander("💡 工期計算方式說明"):
            st.markdown("""
            | 計算方式 | 說明 |
            |---------|------|
            | **日曆天** | 所有日子都算（包含假日與週末） |
            | **工作天** | 只算週一到週五的上班日，不計國定假日、例假日 |
            
            ⚠️ 請留意兩者工期計算方式的差異，妥善規劃履約期程。
            """)
        
        # 保固期限
        col_w1, col_w2 = st.columns([2, 2])
        with col_w1:
            warranty_option = st.selectbox(
                "保固期限 *",
                options=["保固1年", "保固2年", "保固3年", "其他（自訂）"],
                index=0,
                key="req_warranty_option"
            )
        with col_w2:
            if warranty_option == "其他（自訂）":
                warranty_years = st.number_input(
                    "自訂保固年數",
                    min_value=1,
                    max_value=10,
                    value=3,
                    key="req_warranty_years_custom"
                )
            else:
                warranty_years = int(warranty_option.replace("保固", "").replace("年", ""))
                st.markdown("<br>", unsafe_allow_html=True)
                st.caption(f"自驗收合格之日起 {warranty_years} 年")
        
        if warranty_years < 3:
            st.warning("⚠️ 保固期低於3年，請於備考欄說明原因")
            low_warranty_reason = st.text_input(
                "保固期低於3年之原因說明",
                key="req_low_warranty_reason"
            )
        
        st.caption("💡 請與採購規格書-其他事項第4點之保固期一致")
        
        st.divider()
        
        # ===== 廠商資格 =====
        st.subheader("🏢 廠商資格")
        
        st.markdown("**投標廠商之基本資格（請勾選）：**")
        
        # 基本資格 - 必勾選
        st.markdown("📌 **必要資格**")
        qual_registration = st.checkbox(
            "廠商登記或設立之證明（必勾選）",
            value=True,
            key="req_qual_registration"
        )
        
        col_reg1, col_reg2 = st.columns(2)
        with col_reg1:
            qual_company = st.checkbox("具公司登記", value=True, key="req_qual_company")
        with col_reg2:
            qual_business = st.checkbox("具商業登記", key="req_qual_business")
        
        business_type = st.text_input(
            "營業項目列有",
            placeholder="例如：電腦設備買賣業",
            help="請參考常用投標廠商基本資格表",
            key="req_business_type"
        )
        
        qual_credit = st.checkbox(
            "廠商信用之證明（必勾選）",
            value=True,
            key="req_qual_credit"
        )
        
        qual_tax = st.checkbox(
            "廠商納稅之證明（如營業稅或所得稅）",
            key="req_qual_tax"
        )
        
        # 特殊身分
        st.markdown("📌 **特殊身分（選填）**")
        col_sp1, col_sp2 = st.columns(2)
        with col_sp1:
            qual_disability = st.checkbox("為身心障礙福利機構或庇護工場", key="req_qual_disability")
        with col_sp2:
            qual_indigenous = st.checkbox("為原住民廠商", key="req_qual_indigenous")
        
        # 履約能力
        st.markdown("📌 **履約能力之基本資格（選填）**")
        qual_capability = st.checkbox("廠商具有製造、供應或承做能力之證明", key="req_qual_capability")
        qual_ontime = st.checkbox("廠商具有如期履約之證明", key="req_qual_ontime")
        qual_skill = st.checkbox("廠商或其受雇人、從業人員具有專門技能之證明", key="req_qual_skill")
        qual_service = st.checkbox("廠商具有維修、維護或售後服務能力之證明", key="req_qual_service")
        
        qual_other = st.text_input(
            "其他法令規定或主管機關認定者（若無則填「無」）",
            value="無",
            key="req_qual_other"
        )
        
        # 廠商資格說明
        with st.expander("💡 常見廠商資格要求說明"):
            st.markdown("""
            **【許可業務】**
            如藥品及醫藥器材製造及販賣、保險業、冷凍空調業、電信事業、保全業、廢棄物清除及處理等。
            
            **【專門技能證明】**
            政府機關或其授權機構核發之專業、專技或特許證書、執照等。
            
            **【製造供應能力證明】**
            曾完成與招標標的類似之製造、供應或承做之文件、現有或得標後可取得履約所需設備、技術、財力、人力或場所之說明等。
            """)
        
        st.divider()
        
        # ===== 後續擴充與現場勘查 =====
        st.subheader("📋 其他事項")
        
        col_e1, col_e2 = st.columns(2)
        
        with col_e1:
            need_expansion = st.radio(
                "後續擴充",
                options=["不需要", "需要"],
                index=0,
                key="req_need_expansion"
            )
            if need_expansion == "需要":
                st.caption("⚠️ 務必說明：1.擴充期間 2.數量 3.金額")
                expansion_desc = st.text_area(
                    "擴充說明",
                    placeholder="1. 擴充期間：\n2. 數量：\n3. 金額：",
                    height=100,
                    key="req_expansion_desc"
                )
        
        with col_e2:
            need_site_visit = st.radio(
                "現場勘查",
                options=["不需要", "需要"],
                index=0,
                key="req_need_site_visit"
            )
            if need_site_visit == "需要":
                site_contact = st.text_input("聯絡人", key="req_site_contact")
                site_phone = st.text_input("聯絡電話", key="req_site_phone")
        
        st.divider()
        
        # ===== 保證金 =====
        st.subheader("💰 保證金")
        
        col_b1, col_b2, col_b3 = st.columns(3)
        
        with col_b1:
            st.markdown("**押標金**")
            bid_bond_percent = st.slider(
                "押標金比例 (%)",
                min_value=0,
                max_value=5,
                value=5,
                key="req_bid_bond_percent"
            )
            st.caption("通常為標價的5%以內")
            
            with st.expander("💡 押標金說明"):
                st.markdown("""
                廠商投標時向招標機關提供的「誠意保證金」，目的是防止廠商得標後反悔、不簽約或不履行契約。
                
                - 金額通常是標價的5%以內
                - 繳納方式：現金、支票、保證書等
                - 未得標者無息退還
                - 得標者可轉為履約保證金
                """)
        
        with col_b2:
            st.markdown("**履約保證金**")
            need_performance_bond = st.radio(
                "是否需繳納",
                options=["無需繳納", "需繳納"],
                index=0,
                key="req_need_performance_bond"
            )
            
            if need_performance_bond == "無需繳納":
                no_bond_reason = st.selectbox(
                    "免繳理由",
                    options=[
                        "勞務採購",
                        "未達公告金額之工程、財物採購",
                        "依市場交易慣例或採購案特性，無收取之必要"
                    ],
                    key="req_no_bond_reason"
                )
            else:
                performance_bond_percent = st.slider(
                    "履約保證金比例 (%)",
                    min_value=1,
                    max_value=10,
                    value=10,
                    key="req_performance_bond_percent"
                )
                performance_bond_reason = st.selectbox(
                    "收取理由",
                    options=["確保履約品質", "確保廠商如期履約", "其他"],
                    key="req_performance_bond_reason"
                )
            
            st.caption("依法以不逾契約金額之10%為原則")
        
        with col_b3:
            st.markdown("**保固保證金**")
            warranty_bond_percent = st.slider(
                "保固保證金比例 (%)",
                min_value=0,
                max_value=5,
                value=3,
                key="req_warranty_bond_percent"
            )
            st.caption("通常為契約金額的3%~5%")
            
            with st.expander("💡 保固保證金說明"):
                st.markdown("""
                為確保廠商履行保固責任（如修復瑕疵）而預先繳納。
                
                - 待保固期滿且無待解決事項後發還
                - 通常以契約金額的3%~5%計算
                """)
        
        st.divider()
        
        # ===== 簽章欄 =====
        st.subheader("✍️ 簽章資訊")
        
        col_s1, col_s2 = st.columns(2)
        with col_s1:
            applicant_name = st.text_input(
                "請購單位承辦人",
                key="req_applicant_name"
            )
            department = st.text_input(
                "請購單位",
                key="req_department"
            )
        with col_s2:
            supervisor_name = st.text_input(
                "請購單位主管",
                key="req_supervisor_name"
            )
            contact_phone = st.text_input(
                "聯絡電話",
                key="req_contact_phone"
            )
    
    # 右側：預覽與產生
    with col2:
        st.subheader("📄 表單預覽")
        
        # 顯示填寫進度
        required_fields = [case_name, delivery_location, requirement_desc]
        filled_count = sum(1 for f in required_fields if f)
        progress = filled_count / len(required_fields)
        
        st.progress(progress)
        st.caption(f"必填欄位完成度：{filled_count}/{len(required_fields)}")
        
        if progress < 1:
            st.warning("⚠️ 請填寫所有必填欄位（標示 * 者）")
        
        # 預覽資訊
        st.markdown("---")
        st.markdown(f"**採購名稱：** {case_name or '（未填寫）'}")
        st.markdown(f"**交貨地點：** {delivery_location or '（未填寫）'}")
        st.markdown(f"**交貨期限：** {delivery_days} {delivery_type}")
        st.markdown(f"**保固期限：** {warranty_years} 年")
        st.markdown(f"**押標金：** {bid_bond_percent}%")
        
        if need_performance_bond == "需繳納":
            st.markdown(f"**履約保證金：** {performance_bond_percent}%")
        else:
            st.markdown(f"**履約保證金：** 免繳（{no_bond_reason}）")
        
        st.markdown(f"**保固保證金：** {warranty_bond_percent}%")
        
        st.markdown("---")
        
        # 產生按鈕
        if st.button("📋 產生請購說明單", type="primary", use_container_width=True):
            if progress < 1:
                st.error("❌ 請先填寫所有必填欄位！")
            else:
                # 收集廠商資格
                vendor_quals = []
                if qual_registration:
                    qual_text = "廠商登記或設立之證明"
                    if qual_company:
                        qual_text += "（具公司登記）"
                    if qual_business:
                        qual_text += "（具商業登記）"
                    vendor_quals.append(qual_text)
                if business_type:
                    vendor_quals.append(f"營業項目列有：{business_type}")
                if qual_credit:
                    vendor_quals.append("廠商信用之證明")
                if qual_tax:
                    vendor_quals.append("廠商納稅之證明")
                if qual_disability:
                    vendor_quals.append("為身心障礙福利機構或庇護工場")
                if qual_indigenous:
                    vendor_quals.append("為原住民廠商")
                if qual_capability:
                    vendor_quals.append("廠商具有製造、供應或承做能力之證明")
                if qual_ontime:
                    vendor_quals.append("廠商具有如期履約之證明")
                if qual_skill:
                    vendor_quals.append("廠商或其受雇人、從業人員具有專門技能之證明")
                if qual_service:
                    vendor_quals.append("廠商具有維修、維護或售後服務能力之證明")
                if qual_other and qual_other != "無":
                    vendor_quals.append(f"其他：{qual_other}")
                
                # 組合表單資料
                form_data = {
                    "case_number": case_number,
                    "case_name": case_name,
                    "delivery_location": delivery_location,
                    "requirement_desc": requirement_desc,
                    "delivery_days": str(delivery_days),
                    "delivery_type": delivery_type,
                    "warranty_years": str(warranty_years),
                    "vendor_qualifications": vendor_quals,
                    "need_expansion": need_expansion == "需要",
                    "expansion_desc": st.session_state.get("req_expansion_desc", "") if need_expansion == "需要" else "",
                    "need_site_visit": need_site_visit == "需要",
                    "site_contact": st.session_state.get("req_site_contact", "") if need_site_visit == "需要" else "",
                    "site_phone": st.session_state.get("req_site_phone", "") if need_site_visit == "需要" else "",
                    "bid_bond_percent": str(bid_bond_percent),
                    "performance_bond_percent": str(performance_bond_percent) if need_performance_bond == "需繳納" else "",
                    "no_bond_reason": no_bond_reason if need_performance_bond == "無需繳納" else "",
                    "performance_bond_reason": performance_bond_reason if need_performance_bond == "需繳納" else "",
                    "warranty_bond_percent": str(warranty_bond_percent),
                    "applicant_name": applicant_name,
                    "supervisor_name": supervisor_name,
                    "department": department,
                    "contact_phone": contact_phone,
                }
                
                # 產生文件
                try:
                    docx_bytes = RequisitionFormGenerator.generate(form_data)
                    st.session_state["generated_requisition"] = docx_bytes
                    st.session_state["requisition_form_data"] = form_data
                    st.success("✅ 請購說明單已產生！")
                except Exception as e:
                    st.error(f"❌ 產生失敗：{e}")
        
        # 下載按鈕
        if "generated_requisition" in st.session_state:
            st.download_button(
                "📥 下載請購說明單 (DOCX)",
                data=st.session_state["generated_requisition"],
                file_name=f"請購單位說明單_{case_name or datetime.now().strftime('%Y%m%d_%H%M')}.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True
            )
            
            st.info("💡 請列印後由承辦人及單位主管簽章用印")
    
    # 底部法規說明
    st.divider()
    with st.expander("📜 政府採購法第26條"):
        st.markdown("""
        機關辦理公告金額以上之採購，應依功能或效益訂定招標文件。其有國際標準或國家標準者，應從其規定。
        
        機關所擬定、採用或適用之技術規格，其所標示之擬採購產品或服務之特性，諸如品質、性能、安全、尺寸、符號、術語、包裝、標誌及標示或生產程序、方法及評估之程序，**在目的及效果上均不得限制競爭**。
        
        **招標文件不得要求或提及特定之商標或商名、專利、設計或型式、特定來源地、生產者或供應者。但無法以精確之方式說明招標要求，而已在招標文件內註明諸如「或同等品」字樣者，不在此限。**
        """)
