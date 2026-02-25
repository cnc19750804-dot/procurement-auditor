"""
採購規格分析引擎
================
執行規格書合規性審查的核心模組
"""

import re
from datetime import datetime
from typing import List, Tuple, Set
from dataclasses import dataclass

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.data_models import Severity, Issue, AuditResult
from rules.rule_database import BrandDatabase, RulePatterns


@dataclass
class BudgetThresholds:
    """採購金額門檻"""
    SMALL_PURCHASE: int = 150_000      # 小額採購
    OPEN_TENDER: int = 1_500_000       # 公開招標
    SPECIAL_TENDER: int = 10_000_000   # 特殊採購
    LARGE_SCALE: int = 100_000_000     # 大型採購


class ProcurementAnalyzer:
    """採購規格分析引擎
    
    執行完整的規格書合規性審查，包含：
    1. 資安黑名單檢查
    2. 品牌指定檢查
    3. 規則庫檢查
    4. 自訂關鍵字檢查
    5. 金額門檻相關檢查
    6. 教育部補助款核銷期限檢查
    """
    
    def __init__(self, budget: int, custom_keywords: str = "", funding_source: str = "校內款",
                 delivery_days: int = 30, delivery_type: str = "日曆天"):
        """
        Args:
            budget: 預算金額 (NT$)
            custom_keywords: 自訂監測關鍵字 (逗號分隔)
            funding_source: 經費來源 (校內款/政府補助款/補助款+配合款)
            delivery_days: 交貨天數
            delivery_type: 計算方式 (日曆天/工作天)
        """
        self.budget = budget
        self.custom_keywords = self._parse_keywords(custom_keywords)
        self.funding_source = funding_source
        self.delivery_days = delivery_days
        self.delivery_type = delivery_type
        self.thresholds = BudgetThresholds()
        
        # 預載入編譯後的規則
        self._compiled_rules = RulePatterns.get_compiled_rules()
    
    @staticmethod
    def _parse_keywords(keywords_str: str) -> List[str]:
        """解析自訂關鍵字字串"""
        if not keywords_str:
            return []
        return [k.strip() for k in keywords_str.split(",") if k.strip()]
    
    def analyze(self, text: str) -> AuditResult:
        """執行完整分析
        
        Args:
            text: 規格書文字內容
            
        Returns:
            AuditResult 包含所有發現的問題與評分
        """
        # 輸入驗證
        if not text or len(text.strip()) < 10:
            return AuditResult.empty(self.budget)
        
        # 文字預處理
        text = self._preprocess_text(text)
        
        issues: List[Issue] = []
        score = 100
        
        # 1. 資安黑名單檢查 (最優先)
        banned_issues, banned_score = self._check_banned_vendors(text)
        issues.extend(banned_issues)
        score -= banned_score
        
        # 2. 品牌指定檢查
        brand_issues, brand_score = self._check_brand_restrictions(text)
        issues.extend(brand_issues)
        score -= brand_score
        
        # 3. 規則庫檢查
        rule_issues, rule_score = self._check_rule_patterns(text)
        issues.extend(rule_issues)
        score -= rule_score
        
        # 4. 自訂關鍵字檢查
        custom_issues, custom_score = self._check_custom_keywords(text)
        issues.extend(custom_issues)
        score -= custom_score
        
        # 5. 金額門檻相關檢查
        threshold_issues, threshold_score = self._check_budget_thresholds(text)
        issues.extend(threshold_issues)
        score -= threshold_score
        
        # 6. 教育部補助款核銷期限檢查
        subsidy_issues, subsidy_score = self._check_subsidy_deadline()
        issues.extend(subsidy_issues)
        score -= subsidy_score
        
        # 7. 交貨期限合理性檢查（過短可能限制競爭）
        delivery_issues, delivery_score = self._check_delivery_reasonableness()
        issues.extend(delivery_issues)
        score -= delivery_score
        
        return AuditResult(
            issues=issues,
            score=max(0, min(100, score)),  # 確保分數在 0-100
            timestamp=datetime.now().isoformat(),
            budget=self.budget,
            source="",
            text_length=len(text)
        )
    
    @staticmethod
    def _preprocess_text(text: str) -> str:
        """文字預處理"""
        # 移除多餘空白但保留換行
        text = re.sub(r'[ \t]+', ' ', text)
        # 統一全形半形
        text = text.replace('：', ':').replace('，', ',')
        return text.strip()
    
    def _check_banned_vendors(self, text: str) -> Tuple[List[Issue], int]:
        """檢查資安禁用廠商"""
        issues = []
        score_deduct = 0
        
        found = BrandDatabase.is_banned(text)
        
        for keyword, desc in found:
            issues.append(Issue(
                severity=Severity.CRITICAL,
                category="資安合規",
                content=f"偵測到禁用廠商/品牌「{keyword}」- {desc}。",
                suggestion="依資通安全管理法規定，公務機關資通設備不得使用陸資廠商產品，請立即更換規格。",
                legal_basis="資通安全管理法施行細則第4條",
                keywords=[keyword],
                rule_id="BAN001"
            ))
            score_deduct += Severity.CRITICAL.score_deduction
        
        return issues, score_deduct
    
    def _check_brand_restrictions(self, text: str) -> Tuple[List[Issue], int]:
        """檢查品牌指定情形"""
        issues = []
        score_deduct = 0
        
        # 找出所有提及的品牌
        found_brands = BrandDatabase.find_brands(text)
        
        if not found_brands:
            return issues, score_deduct
        
        # 檢查是否有「同等品」字樣
        has_equivalent = bool(re.search(
            r'同等品|同等級|或相當|相當等級|或以上|以上等級', 
            text
        ))
        
        for brand in found_brands:
            if has_equivalent:
                # 有同等品字樣，僅提示
                continue
            
            # 根據金額決定嚴重程度
            if self.budget < self.thresholds.SMALL_PURCHASE:
                issues.append(Issue(
                    severity=Severity.LOW,
                    category="品牌指定",
                    content=f"提及品牌「{brand}」，未加註同等品條款。",
                    suggestion="小額採購雖較彈性，仍建議加註「或同等品」以利執行。",
                    legal_basis="採購法第26條",
                    keywords=[brand],
                    rule_id="BRAND001"
                ))
                score_deduct += Severity.LOW.score_deduction
            else:
                severity = (Severity.HIGH 
                           if self.budget >= self.thresholds.OPEN_TENDER 
                           else Severity.MEDIUM)
                issues.append(Issue(
                    severity=severity,
                    category="品牌綁標",
                    content=f"提及品牌「{brand}」未加註同等品，涉嫌綁標。",
                    suggestion="請補上「(或同等品)」，並載明同等品認定標準。",
                    legal_basis="採購法第26條：不得限制競爭",
                    keywords=[brand],
                    rule_id="BRAND002"
                ))
                score_deduct += severity.score_deduction
        
        return issues, score_deduct
    
    def _check_rule_patterns(self, text: str) -> Tuple[List[Issue], int]:
        """檢查規則庫中的所有規則"""
        issues = []
        score_deduct = 0
        triggered_categories: Set[str] = set()  # 避免同類別重複觸發
        
        for rule in self._compiled_rules:
            # 檢查金額門檻
            if rule.get("budget_threshold"):
                if self.budget < rule["budget_threshold"]:
                    continue
            
            # 檢查正向 pattern
            if not rule["pattern"].search(text):
                continue
            
            # 如果有負向 pattern，需檢查是否不存在
            if rule.get("negative_pattern"):
                if rule["negative_pattern"].search(text):
                    continue  # 已有相關描述，跳過
            
            # 避免同類別過度重複
            category_key = f"{rule['category']}:{rule['id'][:3]}"
            if category_key in triggered_categories:
                continue
            triggered_categories.add(category_key)
            
            # 擷取匹配的關鍵字 (最多3個)
            matches = rule["pattern"].findall(text)
            keywords = matches[:3] if isinstance(matches[0], str) else []
            
            issues.append(Issue(
                severity=rule["severity"],
                category=rule["category"],
                content=f"【{rule['name']}】偵測到潛在問題。",
                suggestion=rule["suggestion"],
                legal_basis=rule.get("legal_basis", ""),
                keywords=keywords,
                rule_id=rule["id"]
            ))
            score_deduct += rule["severity"].score_deduction
        
        return issues, score_deduct
    
    def _check_custom_keywords(self, text: str) -> Tuple[List[Issue], int]:
        """檢查自訂關鍵字"""
        issues = []
        score_deduct = 0
        
        for kw in self.custom_keywords:
            if kw.lower() in text.lower():
                issues.append(Issue(
                    severity=Severity.CUSTOM,
                    category="自訂監測",
                    content=f"偵測到自訂敏感詞「{kw}」。",
                    suggestion="請依機關規定檢視是否需要修正。",
                    keywords=[kw],
                    rule_id="CUSTOM001"
                ))
                score_deduct += Severity.CUSTOM.score_deduction
        
        return issues, score_deduct
    
    def _check_budget_thresholds(self, text: str) -> Tuple[List[Issue], int]:
        """檢查金額門檻相關事項"""
        issues = []
        score_deduct = 0
        
        # 根據經費來源選擇適用的規則
        if self.funding_source == "校內款":
            issues.extend(self._check_school_thresholds(text))
        elif self.funding_source == "政府補助款":
            issues.extend(self._check_government_thresholds(text))
        else:  # 補助款+配合款
            issues.extend(self._check_mixed_thresholds(text))
        
        return issues, score_deduct
    
    def _check_school_thresholds(self, text: str) -> List[Issue]:
        """校內款採購門檻 (依 112 年採購驗收辦法)"""
        issues = []
        
        # 500萬以上：採購小組審議
        if self.budget >= 5000000:
            issues.append(Issue(
                severity=Severity.INFO,
                category="校內規定",
                content="本案金額達500萬元以上，須經採購小組審議。",
                suggestion="依本校採購辦法第6條，500萬元以上採購(非例行性)須經採購小組審議後再送校長核示。",
                legal_basis="康寧大學採購驗收辦法第6條 (112年版)",
                rule_id="K005"
            ))
        
        # 150萬以上：校長核定底價、校長主驗
        if self.budget >= 1500000:
            issues.append(Issue(
                severity=Severity.INFO,
                category="校內規定",
                content="本案金額達150萬元以上，底價由校長核定、校長主驗。",
                suggestion="依本校採購辦法，150萬元以上：(1)底價由校長或其授權人員核定 (2)驗收由校長或其授權人員主驗 (3)主標人員為校長或其授權人員。",
                legal_basis="康寧大學採購驗收辦法第6、8條 (112年版)",
                rule_id="K006"
            ))
        
        # 15萬以上：公開徵求/招標
        elif self.budget >= 150000:
            issues.append(Issue(
                severity=Severity.INFO,
                category="校內規定",
                content="本案金額達15萬元以上，需公開徵求報價或公開招標。",
                suggestion="依本校採購辦法第6條，15萬元以上採購需刊登公告系統公開徵求報價或公開招標；驗收需會同使用單位、會計室及總務處會驗。",
                legal_basis="康寧大學採購驗收辦法第6、8條 (112年版)",
                rule_id="K007"
            ))
        
        return issues
    
    def _check_government_thresholds(self, text: str) -> List[Issue]:
        """政府補助款採購門檻 (依政府採購法)"""
        issues = []
        
        # 強調適用政府採購法
        issues.append(Issue(
            severity=Severity.INFO,
            category="經費來源",
            content="⚠️ 本案為政府補助款，須依政府採購法辦理。",
            suggestion="政府補助款採購應依採購法規定辦理招標、決標、履約及驗收程序，並上網公告於政府採購資訊系統。",
            legal_basis="政府採購法第1條、康寧大學採購驗收辦法第6條第1項",
            rule_id="GOV001"
        ))
        
        # 巨額採購 (1000萬以上)
        if self.budget >= 10000000:
            issues.append(Issue(
                severity=Severity.MEDIUM,
                category="採購法規",
                content="本案為巨額採購 (1000萬元以上)，有特殊規定。",
                suggestion="巨額採購應刊登政府採購公報，等標期不得少於28日，並應依採購法第36條辦理。",
                legal_basis="政府採購法第36條、投標廠商資格與特殊或巨額採購認定標準",
                rule_id="GOV002"
            ))
        
        # 公開招標 (150萬以上)
        if self.budget >= 1500000:
            issues.append(Issue(
                severity=Severity.INFO,
                category="採購法規",
                content="本案達公開招標門檻 (150萬元以上)。",
                suggestion="應公開招標並刊登政府採購公報，等標期不得少於14日。",
                legal_basis="政府採購法第19條、第28條",
                rule_id="GOV003"
            ))
        
        # 公開取得 (10萬~150萬)
        elif self.budget >= 100000:
            issues.append(Issue(
                severity=Severity.INFO,
                category="採購法規",
                content="本案為中小額採購 (10萬~150萬元)。",
                suggestion="得採公開取得三家以上廠商書面報價或企劃書，或採限制性招標。",
                legal_basis="政府採購法第49條、中央機關未達公告金額採購招標辦法",
                rule_id="GOV004"
            ))
        
        return issues
    
    def _check_mixed_thresholds(self, text: str) -> List[Issue]:
        """補助款+配合款混合經費採購門檻"""
        issues = []
        
        # 強調從嚴適用
        issues.append(Issue(
            severity=Severity.MEDIUM,
            category="經費來源",
            content="⚠️ 本案為補助款+配合款混合經費，建議從嚴適用政府採購法。",
            suggestion="混合經費採購，如補助款達一定比例或金額，通常應從嚴適用政府採購法規定辦理，以避免爭議。",
            legal_basis="政府採購法、各補助機關規定",
            rule_id="MIX001"
        ))
        
        # 加入政府採購法門檻
        issues.extend(self._check_government_thresholds(text)[1:])  # 跳過第一項重複提示
        
        return issues
    
    def _check_subsidy_deadline(self) -> Tuple[List[Issue], int]:
        """教育部補助款核銷期限檢查
        
        教育部補助款須於每年12月31日前完成核銷。
        交貨後還需辦理驗收(約3-7天)、付款核銷(約7-14天)、教育部結報(約7-14天)。
        因此建議預留至少30天的作業時間。
        """
        from datetime import timedelta
        
        issues = []
        score_deduct = 0
        
        # 只檢查政府補助款
        if self.funding_source not in ["政府補助款", "補助款+配合款"]:
            return issues, score_deduct
        
        today = datetime.now()
        
        # 計算預計交貨日期
        if self.delivery_type == "日曆天":
            expected_delivery = today + timedelta(days=self.delivery_days)
        else:
            # 工作天：粗估乘以 1.4 (考慮週末)
            expected_delivery = today + timedelta(days=int(self.delivery_days * 1.4))
        
        # 今年底
        year_end = datetime(today.year, 12, 31)
        # 安全交貨期限：11月30日前交貨，預留30天核銷
        safe_deadline = datetime(today.year, 11, 30)
        # 警告期限：12月15日前交貨，時間緊迫
        warning_deadline = datetime(today.year, 12, 15)
        
        # 計算距離年底剩餘天數
        days_remaining = (year_end - expected_delivery).days
        
        if expected_delivery > year_end:
            # 嚴重錯誤：超過年底，無法核銷
            issues.append(Issue(
                severity=Severity.CRITICAL,
                category="核銷期限",
                content=f"⚠️ 教育部補助款核銷警告：預計交貨日 {expected_delivery.strftime('%Y/%m/%d')} 已超過年底！",
                suggestion=f"""本案經費來源為「{self.funding_source}」，依教育部規定須於每年12月31日前完成核銷。
目前設定交貨天數 {self.delivery_days} {self.delivery_type}，預計交貨日為 {expected_delivery.strftime('%Y/%m/%d')}，已超過年底！
交貨後仍需辦理驗收作業(約3-7天)、付款作業(約7-14天)、教育部結報(約7-14天)。
建議處理方式：(1)縮短交貨天數，建議最晚11月底前交貨 (2)或改以校內款支應本案 (3)或將本案調整至次年度辦理""",
                legal_basis="教育部補助及委辦經費核撥結報作業要點",
                rule_id="SUB001"
            ))
            score_deduct += 30  # 嚴重扣分
            
        elif expected_delivery > warning_deadline:
            # 警告：12月中交貨，時間非常緊迫
            issues.append(Issue(
                severity=Severity.HIGH,
                category="核銷期限",
                content=f"⚠️ 教育部補助款核銷警告：預計交貨日 {expected_delivery.strftime('%Y/%m/%d')}，距年底僅剩 {days_remaining} 天！",
                suggestion=f"""本案經費來源為「{self.funding_source}」，預計交貨日 {expected_delivery.strftime('%Y/%m/%d')}。
距離年底僅剩 {days_remaining} 天，扣除核銷作業時間(約21-35天)，時間非常緊迫！
建議：(1)縮短交貨天數，提前交貨 (2)提前準備驗收相關文件 (3)與會計室確認核銷時程""",
                legal_basis="教育部補助及委辦經費核撥結報作業要點",
                rule_id="SUB002"
            ))
            score_deduct += 15  # 中高度扣分
            
        elif expected_delivery > safe_deadline:
            # 提醒：12月初交貨，時間較緊
            issues.append(Issue(
                severity=Severity.MEDIUM,
                category="核銷期限",
                content=f"教育部補助款核銷提醒：預計交貨日 {expected_delivery.strftime('%Y/%m/%d')}，距年底剩餘 {days_remaining} 天",
                suggestion=f"""本案經費來源為「{self.funding_source}」，預計交貨日 {expected_delivery.strftime('%Y/%m/%d')}。
距離年底剩餘 {days_remaining} 天，建議確認廠商可如期交貨、提前準備驗收文件、預留核銷作業時間。""",
                legal_basis="教育部補助及委辦經費核撥結報作業要點",
                rule_id="SUB003"
            ))
            score_deduct += 5  # 輕度扣分
            
        else:
            # 正常：11月底前交貨，時間充裕
            issues.append(Issue(
                severity=Severity.INFO,
                category="核銷期限",
                content=f"✓ 核銷時程確認：預計交貨日 {expected_delivery.strftime('%Y/%m/%d')}，距年底 {days_remaining} 天，時間充裕",
                suggestion="本案交貨時程適當，請確實督促廠商如期交貨。",
                legal_basis="教育部補助及委辦經費核撥結報作業要點",
                rule_id="SUB004"
            ))
            # 不扣分
        
        return issues, score_deduct
    
    def _check_delivery_reasonableness(self) -> Tuple[List[Issue], int]:
        """交貨期限合理性檢查
        
        交貨期過短可能涉及：
        1. 限制競爭：只有特定廠商能在短時間內交貨
        2. 圖利特定廠商：事先已與特定廠商議定
        3. 違反採購法公平競爭原則
        
        依據採購類別與金額，設定合理的最低交貨天數
        """
        issues = []
        score_deduct = 0
        
        # 根據預算金額設定建議最低交貨天數
        # 金額越大，需要的準備時間越長
        if self.budget >= 10_000_000:  # 1000萬以上
            min_days = 60  # 至少60天
            reason = "巨額採購需充足準備時間"
        elif self.budget >= 1_500_000:  # 150萬以上
            min_days = 45  # 至少45天
            reason = "公開招標案需合理等標及備貨時間"
        elif self.budget >= 500_000:  # 50萬以上
            min_days = 30  # 至少30天
            reason = "中型採購需合理備貨時間"
        elif self.budget >= 150_000:  # 15萬以上
            min_days = 14  # 至少14天
            reason = "需公開徵求報價之採購"
        else:  # 15萬以下小額採購
            min_days = 7  # 至少7天
            reason = "小額採購"
        
        # 換算實際天數（工作天需乘以1.4）
        actual_days = self.delivery_days
        if self.delivery_type == "工作天":
            actual_days = int(self.delivery_days * 1.4)
        
        # 檢查是否過短
        if actual_days < min_days:
            shortage = min_days - actual_days
            
            if actual_days < min_days * 0.5:
                # 嚴重過短：不到建議天數的一半
                issues.append(Issue(
                    severity=Severity.HIGH,
                    category="交貨期限",
                    content=f"⚠️ 交貨期限疑慮：{self.delivery_days} {self.delivery_type} 明顯過短，可能限制競爭！",
                    suggestion=f"""本案預算 {self.budget:,} 元，交貨期限僅 {self.delivery_days} {self.delivery_type}，
遠低於建議最低天數 {min_days} 天（{reason}）。

交貨期過短可能涉及：
• 限制競爭：僅特定廠商有現貨或產能可配合
• 圖利特定廠商：事先已與廠商議定規格及交期
• 違反採購法第6條公平合理原則

建議：
1. 延長交貨期限至 {min_days} 天以上
2. 若確有急迫需求，應於簽呈敘明理由
3. 檢視是否有預先洽定廠商之情形""",
                    legal_basis="政府採購法第6條（公平合理原則）、第26條（限制競爭）",
                    rule_id="DLV001"
                ))
                score_deduct += 20
                
            else:
                # 稍短：介於一半到建議天數之間
                issues.append(Issue(
                    severity=Severity.MEDIUM,
                    category="交貨期限",
                    content=f"交貨期限偏短：{self.delivery_days} {self.delivery_type}，建議至少 {min_days} 天",
                    suggestion=f"""本案預算 {self.budget:,} 元，交貨期限 {self.delivery_days} {self.delivery_type}，
低於建議最低天數 {min_days} 天（{reason}），差距 {shortage} 天。

建議評估：
1. 市場上是否有多家廠商可於此期限內交貨？
2. 是否會因交期過短而減少投標廠商？
3. 若有正當理由，建議於簽呈中說明""",
                    legal_basis="政府採購法第6條（公平合理原則）",
                    rule_id="DLV002"
                ))
                score_deduct += 10
        
        # 額外檢查：政府補助款 + 極短交期的特殊警示
        if self.funding_source in ["政府補助款", "補助款+配合款"]:
            if actual_days <= 7:
                issues.append(Issue(
                    severity=Severity.HIGH,
                    category="交貨期限",
                    content=f"⚠️ 政府補助款採購交期僅 {self.delivery_days} {self.delivery_type}，須特別說明理由",
                    suggestion="""政府補助款採購應更加注意程序正當性。
極短交貨期限容易被質疑：
• 是否事先已與廠商議定？
• 是否有急迫情形未依規定簽報？
• 是否涉及分批採購規避監督？

建議立即檢視採購程序是否完備。""",
                    legal_basis="政府採購法第6條、教育部補助及委辦經費核撥結報作業要點",
                    rule_id="DLV003"
                ))
                score_deduct += 15
        
        return issues, score_deduct


class ContentOptimizer:
    """規格書內容優化器"""
    
    @staticmethod
    def optimize(text: str, issues: List[Issue]) -> Tuple[str, List[str]]:
        """根據審查結果生成優化後的規格書內容
        
        Args:
            text: 原始規格書內容
            issues: 審查發現的問題列表
            
        Returns:
            (優化後內容, 修改項目列表)
        """
        optimized = text
        modifications = []
        
        for issue in issues:
            # 品牌問題：加上同等品
            if issue.category in ["品牌指定", "品牌綁標"]:
                for kw in issue.keywords:
                    if kw and kw in optimized and "同等品" not in optimized:
                        optimized = optimized.replace(kw, f"{kw} (或同等品)")
                        modifications.append(f"✓ 已在「{kw}」後補上「(或同等品)」")
            
            # 資安禁用品牌：標記需更換
            elif issue.category == "資安合規":
                for kw in issue.keywords:
                    if kw and kw in optimized:
                        optimized = optimized.replace(kw, f"【待更換：{kw}】")
                        modifications.append(f"⚠ 已標記禁用品牌「{kw}」待更換")
            
            # 原廠授權問題
            elif "原廠授權" in issue.content:
                if "原廠授權" in optimized:
                    optimized = optimized.replace(
                        "原廠授權", 
                        "原廠或其授權代理商出具之"
                    )
                    modifications.append(
                        "✓ 已修正「原廠授權」為「原廠或其授權代理商出具之」"
                    )
            
            # 出國規範：補充本國航空
            elif issue.category == "出國規範" and "本國籍" in issue.suggestion:
                if "機票" in optimized and "本國籍" not in optimized:
                    optimized = optimized.replace(
                        "機票", 
                        "機票 (優先搭乘本國籍航空公司班機)"
                    )
                    modifications.append("✓ 已補充「優先搭乘本國籍航空公司班機」")
            
            # 工程安衛費
            elif issue.category == "工程規範" and "安衛費" in issue.content:
                if "安衛費" not in optimized and "安全衛生" not in optimized:
                    optimized += "\n\n【待補充】職業安全衛生費用：依工程規模編列，約佔總價 2.5%~3%。"
                    modifications.append("✓ 已補充安衛費相關條款")
            
            # 勞務勞健保
            elif issue.category == "勞務規範" and "勞健保" in issue.suggestion:
                if "勞健保" not in optimized and "勞工保險" not in optimized:
                    optimized += "\n\n【待補充】廠商應依法為派駐人員投保勞工保險及全民健康保險。"
                    modifications.append("✓ 已補充勞健保相關條款")
            
            # 資訊規範：資料歸屬
            elif issue.category == "資訊規範" and "歸屬" in issue.content:
                if "智慧財產權" not in optimized and "著作權" not in optimized:
                    optimized += "\n\n【待補充】智慧財產權歸屬：本案客製開發之系統原始碼及相關文件著作權歸機關所有。"
                    modifications.append("✓ 已補充智慧財產權歸屬條款")
        
        return optimized, modifications
