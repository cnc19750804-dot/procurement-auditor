"""
單元測試
========
測試核心分析邏輯
"""

import pytest
import sys
import os

# 設定模組路徑
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.data_models import Severity, Issue, AuditResult
from rules.rule_database import BrandDatabase, RulePatterns
from analyzers.analyzer import ProcurementAnalyzer, ContentOptimizer


class TestSeverity:
    """測試 Severity 列舉"""
    
    def test_severity_properties(self):
        """測試屬性存取"""
        assert Severity.CRITICAL.label == "⛔ 違法風險"
        assert Severity.CRITICAL.score_deduction == 40
        assert Severity.CRITICAL.color == "#dc3545"
    
    def test_all_severities_have_properties(self):
        """測試所有嚴重度都有完整屬性"""
        for severity in Severity:
            assert severity.label
            assert isinstance(severity.score_deduction, int)
            assert severity.color.startswith("#")


class TestBrandDatabase:
    """測試品牌資料庫"""
    
    def test_banned_vendor_detection(self):
        """測試禁用廠商偵測"""
        text = "本案使用 Hikvision 攝影機進行監控"
        found = BrandDatabase.is_banned(text)
        
        assert len(found) >= 1
        assert any("Hikvision" in kw for kw, _ in found)
    
    def test_banned_vendor_chinese(self):
        """測試中文禁用廠商偵測"""
        text = "採購華為路由器一批"
        found = BrandDatabase.is_banned(text)
        
        assert len(found) >= 1
        assert any("華為" in kw for kw, _ in found)
    
    def test_no_banned_vendor(self):
        """測試無禁用廠商情況"""
        text = "採購 Dell 電腦及 HP 印表機"
        found = BrandDatabase.is_banned(text)
        
        assert len(found) == 0
    
    def test_find_brands(self):
        """測試品牌偵測"""
        text = "規格：Dell 桌機或 ASUS 筆電"
        found = BrandDatabase.find_brands(text)
        
        assert "Dell" in found
        assert "ASUS" in found
    
    def test_find_chinese_brands(self):
        """測試中文品牌偵測"""
        text = "採購樂高教具一批"
        found = BrandDatabase.find_brands(text)
        
        assert "樂高" in found


class TestProcurementAnalyzer:
    """測試採購分析引擎"""
    
    def test_empty_text(self):
        """測試空文字輸入"""
        analyzer = ProcurementAnalyzer(budget=1000000)
        result = analyzer.analyze("")
        
        assert result.score == 0
        assert len(result.issues) == 0
    
    def test_short_text(self):
        """測試過短文字輸入"""
        analyzer = ProcurementAnalyzer(budget=1000000)
        result = analyzer.analyze("短")
        
        assert result.score == 0
    
    def test_banned_vendor_critical(self):
        """測試禁用廠商產生嚴重問題"""
        analyzer = ProcurementAnalyzer(budget=1000000)
        result = analyzer.analyze("本案採購 Hikvision 監視器 10 組")
        
        assert any(i.severity == Severity.CRITICAL for i in result.issues)
        assert result.score < 100
    
    def test_brand_with_equivalent(self):
        """測試品牌加同等品不報錯"""
        analyzer = ProcurementAnalyzer(budget=1000000)
        result = analyzer.analyze("採購 Dell 電腦或同等品 10 台")
        
        brand_issues = [i for i in result.issues if i.category == "品牌綁標"]
        assert len(brand_issues) == 0
    
    def test_brand_without_equivalent_high_budget(self):
        """測試高預算品牌無同等品"""
        analyzer = ProcurementAnalyzer(budget=2000000)
        result = analyzer.analyze("採購 Dell 電腦 10 台，規格如下...")
        
        brand_issues = [i for i in result.issues 
                       if i.category in ["品牌指定", "品牌綁標"]]
        assert len(brand_issues) > 0
    
    def test_brand_low_budget_lower_severity(self):
        """測試低預算品牌問題較低嚴重度"""
        analyzer = ProcurementAnalyzer(budget=100000)  # 小額採購
        result = analyzer.analyze("採購 Dell 電腦 1 台")
        
        brand_issues = [i for i in result.issues 
                       if i.category in ["品牌指定", "品牌綁標"]]
        
        # 小額採購應為低嚴重度
        for issue in brand_issues:
            assert issue.severity in [Severity.LOW, Severity.MEDIUM]
    
    def test_rule_pattern_matching(self):
        """測試規則模式匹配"""
        analyzer = ProcurementAnalyzer(budget=1000000)
        result = analyzer.analyze("投標廠商需提供原廠授權證明文件")
        
        assert any("原廠授權" in i.content for i in result.issues)
    
    def test_engineering_safety_rule(self):
        """測試工程安衛費規則"""
        analyzer = ProcurementAnalyzer(budget=5000000)
        result = analyzer.analyze("本案為辦公室裝修工程，施工期間 90 天")
        
        # 應偵測到缺少安衛費
        safety_issues = [i for i in result.issues if "安衛" in i.content]
        assert len(safety_issues) > 0
    
    def test_custom_keyword_detection(self):
        """測試自訂關鍵字偵測"""
        analyzer = ProcurementAnalyzer(budget=1000000, custom_keywords="乖乖,特殊")
        result = analyzer.analyze("本案為特殊採購，廠商需提供乖乖一包")
        
        custom_issues = [i for i in result.issues if i.category == "自訂監測"]
        assert len(custom_issues) >= 2
    
    def test_score_calculation(self):
        """測試分數計算"""
        analyzer = ProcurementAnalyzer(budget=1000000)
        
        # 無問題應為 100 分
        clean_result = analyzer.analyze("這是一份合規的規格書，採購桌椅一批。")
        # 注意：可能會觸發一些提醒，但分數應接近 100
        
        # 有禁用品牌應大幅扣分
        bad_result = analyzer.analyze("本案採購 Huawei 路由器及 Hikvision 監視器")
        
        assert bad_result.score < clean_result.score


class TestContentOptimizer:
    """測試內容優化器"""
    
    def test_add_equivalent_to_brand(self):
        """測試品牌加同等品"""
        text = "採購 Dell 電腦 10 台"
        issues = [
            Issue(
                severity=Severity.HIGH,
                category="品牌綁標",
                content="提及品牌「Dell」未加註同等品",
                suggestion="請補上「(或同等品)」",
                keywords=["Dell"]
            )
        ]
        
        optimized, mods = ContentOptimizer.optimize(text, issues)
        
        assert "同等品" in optimized
        assert len(mods) > 0
    
    def test_mark_banned_vendor(self):
        """測試標記禁用廠商"""
        text = "使用 Hikvision 監視器"
        issues = [
            Issue(
                severity=Severity.CRITICAL,
                category="資安合規",
                content="偵測到禁用品牌 Hikvision",
                suggestion="請更換",
                keywords=["Hikvision"]
            )
        ]
        
        optimized, mods = ContentOptimizer.optimize(text, issues)
        
        assert "待更換" in optimized
        assert len(mods) > 0


class TestAuditResult:
    """測試審查結果"""
    
    def test_critical_count(self):
        """測試嚴重問題計數"""
        result = AuditResult(
            issues=[
                Issue(Severity.CRITICAL, "cat", "content", "suggestion"),
                Issue(Severity.HIGH, "cat", "content", "suggestion"),
                Issue(Severity.MEDIUM, "cat", "content", "suggestion"),
                Issue(Severity.LOW, "cat", "content", "suggestion"),
            ],
            score=50,
            timestamp="2024-01-01",
            budget=1000000,
            source="test",
            text_length=100
        )
        
        assert result.critical_count == 2  # CRITICAL + HIGH
    
    def test_is_compliant(self):
        """測試合規判定"""
        compliant = AuditResult([], 85, "", 0, "", 0)
        not_compliant = AuditResult([], 60, "", 0, "", 0)
        
        assert compliant.is_compliant
        assert not not_compliant.is_compliant
    
    def test_to_dict(self):
        """測試序列化"""
        result = AuditResult(
            issues=[Issue(Severity.LOW, "cat", "content", "suggestion")],
            score=90,
            timestamp="2024-01-01",
            budget=1000000,
            source="test",
            text_length=100
        )
        
        data = result.to_dict()
        
        assert data["score"] == 90
        assert data["budget"] == 1000000
        assert len(data["issues"]) == 1


class TestRulePatterns:
    """測試規則模式"""
    
    def test_compiled_rules_cached(self):
        """測試規則編譯快取"""
        rules1 = RulePatterns.get_compiled_rules()
        rules2 = RulePatterns.get_compiled_rules()
        
        # 應該是同一個物件 (快取)
        assert rules1 is rules2
    
    def test_all_rules_have_required_fields(self):
        """測試所有規則都有必要欄位"""
        rules = RulePatterns.get_compiled_rules()
        
        for rule in rules:
            assert "id" in rule
            assert "name" in rule
            assert "pattern" in rule
            assert "severity" in rule
            assert "category" in rule
            assert "suggestion" in rule


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
