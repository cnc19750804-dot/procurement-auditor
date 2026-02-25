"""
資訊服務採購契約範本 (113.12.26版本)
"""

from typing import Dict, Any, Optional
from datetime import datetime


class ITServiceContractTemplate113:
    """113年版資訊服務採購契約範本"""
    
    @classmethod
    def get_full_contract(cls, case_info: Dict[str, Any], options: Optional[Dict[str, Any]] = None) -> str:
        if options is None:
            options = cls._get_default_options()
        vars = cls._prepare_variables(case_info, options)
        
        sections = [
            cls._get_header(vars),
            cls._get_article_1(vars),
            cls._get_article_2(vars),
            cls._get_article_3(vars),
            cls._get_article_4(vars),
            cls._get_article_5(vars),
            cls._get_article_6(vars),
            cls._get_article_7(vars),
            cls._get_article_8(vars),
            cls._get_article_9(vars),
            cls._get_article_10(vars),
            cls._get_article_11(vars),
            cls._get_article_12(vars),
            cls._get_article_13(vars),
            cls._get_article_14(vars),
            cls._get_article_15(vars),
            cls._get_article_16(vars),
            cls._get_article_17(vars),
            cls._get_article_18(vars),
            cls._get_article_19(vars),
            cls._get_article_20(vars),
            cls._get_article_21(vars),
            cls._get_signature_block(vars),
        ]
        return "\n\n".join(sections)
    
    @staticmethod
    def _get_default_options() -> Dict[str, Any]:
        return {
            "payment_method": "total",
            "service_type": "development",
            "has_performance_bond": True,
            "performance_bond_percent": 10,
            "warranty_years": 1,
            "warranty_bond_percent": 5,
            "delay_penalty_rate": 1,
            "delay_penalty_max": 20,
            "calendar_days": True,
            "has_sla": True,
        }
    
    @staticmethod
    def _prepare_variables(case_info: Dict[str, Any], options: Dict[str, Any]) -> Dict[str, Any]:
        budget = case_info.get("budget", 0)
        today = datetime.now()
        return {
            "case_name": case_info.get("case_name", "資訊服務採購案"),
            "case_number": case_info.get("case_number", ""),
            "budget": budget,
            "budget_text": f"{budget:,}" if budget else "_______",
            "service_days": case_info.get("delivery_days", "180"),
            "warranty_years": case_info.get("warranty_years", options.get("warranty_years", 1)),
            "service_location": case_info.get("delivery_location", "機關指定地點"),
            "today_year": today.year - 1911,
            "today_month": today.month,
            "today_day": today.day,
            **options
        }
    
    @staticmethod
    def _get_header(vars: Dict) -> str:
        return f"""資訊服務採購契約書
(依據政府採購法113.12.26版本)

採購案號：{vars['case_number']}
案    名：{vars['case_name']}

招標機關(以下簡稱機關)：康寧學校財團法人康寧大學
得標廠商(以下簡稱廠商)：__________________

雙方同意依政府採購法(以下簡稱採購法)及其主管機關訂定之規定訂定本契約，共同遵守，其條款如下："""

    @staticmethod
    def _get_article_1(vars: Dict) -> str:
        return """第一條  契約文件及效力

(一)契約包括下列文件：
    1.招標文件及其變更或補充。
    2.投標文件及其變更或補充。
    3.決標文件及其變更或補充。
    4.契約本文、附件及其變更或補充。
    5.依契約所提出之履約文件或資料。

(二)契約文件，包括以書面、錄音、錄影、照相、微縮、電子數位資料或樣品等方式呈現之原件或複製品。

(三)契約所含各種文件之內容如有不一致之處，除另有規定外，依下列原則處理：
    1.招標文件內之投標須知及契約條款優於招標文件內之其他文件所附記之條款。
    2.招標文件之內容優於投標文件之內容。
    3.文件經機關審定之日期較新者優於審定日期較舊者。
    4.決標紀錄之內容優於開標或議價紀錄之內容。

(四)契約文件之一切約定得互為補充，如仍有不明確之處，應依公平合理原則解釋之。

(五)契約文字以中文為準。

(六)經雙方代表人簽署契約正本2份，機關及廠商各執1份。"""

    @staticmethod
    def _get_article_2(vars: Dict) -> str:
        return f"""第二條  履約標的

(一)機關辦理事項：
    1.提供履約所需之場地及必要協助。
    2.指派專人辦理履約管理及驗收相關事宜。
    3.提供廠商履約所需之既有系統文件及相關資料。

(二)廠商應給付之標的及工作事項：
    案  名：{vars['case_name']}
    服務內容：詳如規格書(附件)
    服務地點：{vars['service_location']}

    服務項目：
    * 應用軟體系統開發服務
    * 應用軟體系統維護服務
    * 硬體設備維護服務

(三)廠商提供服務，應於契約約定時間內提出建議書，就服務之範圍、內容、使用之技術、所需之人員、時程、服務水準、測試方式等向機關提出建議。

(四)履約標的涉及共通性應用程式介面開發或整合者，應依國家發展委員會訂定之共通性應用程式介面規範辦理。"""

    @staticmethod
    def _get_article_3(vars: Dict) -> str:
        return f"""第三條  契約價金之給付

契約價金結算方式：

總包價法。契約價金：新臺幣 {vars['budget_text']} 元整(含稅)

契約價金包含廠商完成本契約所需之一切費用，包括人事費、材料費、設備費、管理費、保險費、利潤及稅捐等。"""

    @staticmethod
    def _get_article_4(vars: Dict) -> str:
        return """第四條  契約價金之調整

(一)驗收結果與規定不符，而不妨礙安全及使用需求，經機關檢討不必拆換、更換確有困難，得於必要時減價收受。

(二)契約價金採總包價法者，未列入標價清單之項目或數量，其已於契約載明應由廠商施作或供應者，仍應由廠商負責供應或施作。

(三)契約價金，除另有規定外，含廠商及其人員依中華民國法令應繳納之稅捐、規費及強制性保險之保險費。

(四)廠商履約遇有下列政府行為之一，致履約費用增加或減少者，契約價金得予調整：
    1.政府法令之新增或變更。
    2.稅捐或規費之新增或變更。
    3.政府公告、公定或管制價格或費率之變更。"""

    @staticmethod
    def _get_article_5(vars: Dict) -> str:
        return """第五條  契約價金之給付條件

(一)分期付款：
    1.機關應於建議書核定後，支付廠商契約價金之20%。
    2.機關應於廠商完成系統分析工作後，支付廠商契約價金之20%。
    3.機關應於廠商完成系統設計工作後，支付廠商契約價金之20%。
    4.機關應於廠商完成測試、安裝、訓練，經驗收後，支付廠商契約價金之30%。
    5.機關應於系統上線經驗收後，支付廠商契約價金之10%。

(二)廠商於符合各期付款條件後提出證明文件。機關於15工作天內完成審核程序後付款。

(三)廠商履約有下列情形之一者，機關得暫停給付契約價金：
    1.履約實際進度落後預定進度達20%以上者。
    2.履約有瑕疵經書面通知改善而屆期未改善者。
    3.未履行契約應辦事項，經通知仍延不履行者。

(四)廠商請領契約價金時應提出統一發票。"""

    @staticmethod
    def _get_article_6(vars: Dict) -> str:
        return """第六條  稅捐

(一)以新臺幣報價之項目，除招標文件另有規定外，應含營業稅。

(二)以外幣報價之勞務費用或權利金，加計營業稅後與其他廠商之標價比較。

(三)外國廠商在中華民國境內發生之勞務費或權利金收入，於領取價款時按當時之稅率繳納營利事業所得稅。"""

    @staticmethod
    def _get_article_7(vars: Dict) -> str:
        day_type = "日曆天" if vars.get("calendar_days", True) else "工作天"
        return f"""第七條  履約期限

(一)履約期限：廠商應於決標日起 {vars['service_days']} {day_type}內完成履約。

(二)本契約所稱日數，以{day_type}計算。

(三)契約如需辦理變更，履約期限得由雙方視實際需要議定增減之。

(四)履約期限延期：有下列情形之一，且確非可歸責於廠商，得申請展延：
    1.發生契約規定不可抗力之事故。
    2.機關要求全部或部分暫停履約。
    3.因辦理契約變更或增加履約標的數量或項目。
    4.機關應辦事項未及時辦妥。
    5.其他非可歸責於廠商之情形，經機關認定者。

(五)維護時間：故障修復須於通知後8小時內維修完畢。"""

    @staticmethod
    def _get_article_8(vars: Dict) -> str:
        return """第八條  履約管理

(一)與契約履約標的有關之其他標的，經機關交由其他廠商承包時，廠商有與其他廠商互相協調配合之義務。

(二)廠商提供服務之團隊：
    1.廠商應於契約生效後10個工作天內組成專業服務團隊。
    2.廠商應提出服務團隊成員名冊，交由機關認可。
    3.廠商團隊成員異動時，應提供具相當資格條件人員供機關審核。
    4.廠商團隊成員應簽署保密同意書。

(三)廠商應依機關所訂時間，履行出席、報告義務：
    1.工作計畫：得標後20日內提出。
    2.月工作報告：每月10日前提出。
    3.結案報告：完成所有服務工作時提出。

(四)轉包及分包：
    1.廠商不得將契約轉包。
    2.分包廠商須經機關審查。
    3.廠商對分包廠商履約部分，仍應負完全責任。
    4.違反轉包規定時，機關得解除契約、沒收保證金。
    5.不得以陸資資訊服務業者為分包廠商。

(五)契約內容有須保密者，廠商未經機關書面同意，不得洩漏予第三人。

(六)勞工權益保障：派駐勞工薪資應高於最低工資1.1倍。

(七)資通安全：應符合CNS 27001或其他國家標準。"""

    @staticmethod
    def _get_article_9(vars: Dict) -> str:
        return """第九條  履約標的品管

(一)廠商在履約中，應對履約品質依照契約有關規範，嚴予控制，並辦理自主檢查。

(二)機關於廠商履約期間如發現廠商履約品質不符合契約規定，得通知廠商限期改善或改正。

(三)廠商應免費提供機關依契約辦理審查、查驗、測試或檢驗所必須之設備及資料。

(四)審查、查驗、測試或檢驗結果不符合契約規定者，機關得予拒絕，廠商應免費改善或改正。

(五)機關得定期或不定期派員檢查或稽核廠商提供之服務。"""

    @staticmethod
    def _get_article_10(vars: Dict) -> str:
        return """第十條  保險

(一)廠商應於履約期間辦理下列保險：
    雇主及第三人意外責任險

(二)保險內容：
    1.被保險人：以機關及廠商為共同被保險人。
    2.保險金額：契約價金總額2倍。
    3.保險期間：自簽約日起至契約所定履約期限之日止。

(三)廠商未依契約規定辦理保險者，其損失或損害賠償，由廠商負擔。

(四)廠商應依中華民國法規為其員工投保勞工保險、勞工職業災害保險、全民健康保險。"""

    @staticmethod
    def _get_article_11(vars: Dict) -> str:
        perf_percent = vars.get("performance_bond_percent", 10)
        warranty_percent = vars.get("warranty_bond_percent", 5)
        return f"""第十一條  保證金

(一)保證金之發還：
    1.履約保證金於履約驗收合格且無待解決事項後30日內發還。
    2.保固保證金於保固期滿且無待解決事項後30日內發還。

(二)廠商所繳納之履約保證金及其孳息得部分或全部不予發還之情形：
    1.違反採購法第65條規定轉包者，全部保證金。
    2.因可歸責於廠商之事由，致終止或解除契約者。
    3.查驗或驗收不合格，且未於通知期限內依規定辦理者。

(三)履約保證金：契約總價之 {perf_percent}%
(四)保固保證金：契約總價之 {warranty_percent}%"""

    @staticmethod
    def _get_article_12(vars: Dict) -> str:
        return """第十二條  驗收

(一)廠商履約所供應或完成之標的，應符合契約規定，具備一般可接受之專業及技術水準。

(二)驗收程序：
    1.測試工作須依測試計畫書之規定進行。
    2.測試結果紀錄，凡歸屬廠商責任之異常紀錄，廠商須全部修改完成，始得同意驗收。
    3.機關接獲廠商所交付之產品，應於30日內審查。

(三)廠商履約結果經機關驗收有瑕疵者，機關得要求廠商於指定期限內改正。

(四)因可歸責於廠商之事由，致履約有瑕疵者，機關得請求損害賠償。"""

    @staticmethod
    def _get_article_13(vars: Dict) -> str:
        warranty = vars.get("warranty_years", 1)
        return f"""第十三條  保固

(一)保固期：本履約標的自全部完成履約經驗收合格日之日起，由廠商保固 {warranty} 年。

(二)保固期內發現瑕疵者，由機關通知廠商改正。

(三)凡在保固期內發現瑕疵，應由廠商於機關指定之期限內負責免費無條件改正。

(四)保固期內，採購標的因瑕疵致無法使用時，該無法使用之期間得不計入保固期。"""

    @staticmethod
    def _get_article_14(vars: Dict) -> str:
        rate = vars.get("delay_penalty_rate", 1)
        max_percent = vars.get("delay_penalty_max", 20)
        return f"""第十四條  遲延履約

(一)逾期違約金，以日為單位，每日依契約價金總額千分之{rate}計算。

(二)違約金之支付，機關得自應付價金中扣抵；其有不足者，得通知廠商繳納或自保證金扣抵。

(三)逾期違約金為損害賠償額預定性違約金，其總額以契約價金總額之{max_percent}%為上限。

(四)機關及廠商因不可抗力或不可歸責於契約當事人之事由，致未能依時履約者，得延長履約期限。"""

    @staticmethod
    def _get_article_15(vars: Dict) -> str:
        return """第十五條  違約及服務績效違約金

(一)違約認定：凡任何一方未依本契約之規定履行應盡之義務者，即視為違約。

(二)損害賠償之範圍，以填補他方所受損害及所失利益為限。損害賠償金額上限為契約價金總額。

(三)服務績效違約金：
    系統可用率不足98%，每不足1%計1點
    故障修復逾時，每逾4小時計1點
    資安事件通報逾時，每逾1小時計1點
    
    每點違約金金額為新臺幣5,000元，總額以契約價金總額之20%為上限。"""

    @staticmethod
    def _get_article_16(vars: Dict) -> str:
        return """第十六條  權利及責任

(一)廠商應擔保第三人就履約標的，對於機關不得主張任何權利。

(二)廠商履約，其有侵害第三人合法權益時，應由廠商負責處理並承擔一切法律責任及費用。

(三)智慧財產權：
    1.廠商保證開發之軟體係自己所開發或已獲得第三人之授權。
    2.以廠商為著作人，機關取得著作財產權。
    3.廠商使用開源軟體時，應交付開源軟體清單。

(四)資通安全責任：
    1.廠商應遵守資通安全管理法及相關規範。
    2.廠商交付之軟硬體應先檢查是否內藏惡意程式。
    3.契約終止後，廠商應刪除或銷毀機關之相關資料。
    4.發生資安事件時，須於1小時內通報機關。"""

    @staticmethod
    def _get_article_17(vars: Dict) -> str:
        return """第十七條  契約變更及轉讓

(一)機關於必要時得通知廠商變更契約，廠商於接獲通知後，應於10日內向機關提出變更之相關文件。

(二)廠商於機關接受其所提出須變更之相關文件前，不得自行變更契約。

(三)契約之變更，非經機關及廠商雙方合意，作成書面紀錄，並簽名或蓋章者，無效。

(四)廠商不得將契約之部分或全部轉讓予他人。但因公司分割經機關書面同意轉讓者，不在此限。"""

    @staticmethod
    def _get_article_18(vars: Dict) -> str:
        return """第十八條  契約終止、解除及暫停執行

(一)廠商履約有下列情形之一者，機關得以書面通知廠商終止契約或解除契約：
    1.違反不得轉包之規定。
    2.廠商或其人員犯採購法第87條至第92條規定之罪，經判決有罪確定。
    3.因可歸責於廠商之事由，致延誤履約期限，情節重大者。
    4.偽造或變造契約或履約相關文件者。
    5.擅自減省工料情節重大。
    6.無正當理由而不履行契約。
    7.審查、查驗或驗收不合格，且未於通知期限內依規定辦理。
    8.有破產或其他重大情事，致無法繼續履約。
    9.違反資通安全相關法令，情節重大者。

(二)契約因政策變更，廠商依契約繼續履行反而不符公共利益者，機關得終止或解除契約，並補償廠商因此所受之損失。

(三)本契約終止後之後續事宜處理：
    1.廠商應於契約終止日起30個工作天內完成系統移轉。
    2.廠商應立即返還或銷毀機關所有之資料。"""

    @staticmethod
    def _get_article_19(vars: Dict) -> str:
        return """第十九條  爭議處理

(一)機關與廠商因履約而生爭議者，應依法令及契約規定，考量公共利益及公平合理，本誠信和諧，盡力協調解決之。其未能達成協議者，得以下列方式處理之：
    1.依採購法第85條之1規定向採購申訴審議委員會申請調解。
    2.經契約雙方同意並訂立仲裁協議書後，依仲裁法規定提付仲裁。
    3.提起民事訴訟。

(二)本契約以中華民國法律為準據法，並以機關所在地之地方法院為第一審管轄法院。"""

    @staticmethod
    def _get_article_20(vars: Dict) -> str:
        return """第二十條  保密及安全需求

(一)廠商承諾於本契約有效期間內及本契約期滿或終止後，對於所得知或持有一切機關之公務秘密及業務秘密，均應以善良管理人之注意妥為保管及確保其秘密性。

(二)非經機關事前書面同意，廠商不得將該等秘密洩漏、告知、交付第三人。

(三)廠商應要求其團隊成員簽署保密同意書。

(四)保密之文件及資料，係指：
    1.機關在業務上認為不對外公開之一切文件及資料。
    2.依法令須保密或受保護之文件及資料，例如個人資料保護法所規定者。

(五)其餘涉及資通安全事項，依行政院國家資通安全會報技術服務中心共通規範辦理。"""

    @staticmethod
    def _get_article_21(vars: Dict) -> str:
        return """第二十一條  其他

(一)廠商對於履約所僱用之人員，不得有歧視性別、原住民、身心障礙或弱勢團體人士之情事。

(二)廠商履約時不得僱用機關之人員或受機關委託辦理契約事項之機構之人員。

(三)廠商授權之代表應通曉中文。

(四)機關及廠商於履約期間應分別指定授權代表，為履約期間雙方協調與契約有關事項之代表人。

(五)依據政治獻金法第7條規定，與政府機關有巨額採購契約，且在履約期間之廠商，不得捐贈政治獻金。

(六)本契約未載明之事項，依採購法及民法等相關法令。"""

    @staticmethod
    def _get_signature_block(vars: Dict) -> str:
        return f"""
===============================================================

立契約書人

機  關：康寧學校財團法人康寧大學
代表人：                          (簽章)
地  址：臺北市內湖區康寧路三段75巷137號


廠  商：
代表人：                          (簽章)
統一編號：
地  址：


中  華  民  國  {vars['today_year']}  年  {vars['today_month']}  月  {vars['today_day']}  日"""
