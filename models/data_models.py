"""
資料模型定義
============
定義系統核心資料結構：Severity, Issue, AuditResult, RulePattern 等
"""

from dataclasses import dataclass, field
from typing import List, Optional, Pattern
from enum import Enum
from datetime import datetime
import re


class Severity(Enum):
    """風險等級列舉
    
    格式: (顯示標籤, 扣分權重, 顏色代碼)
    """
    CRITICAL = ("⛔ 違法風險", 40, "#dc3545")
    HIGH = ("🔴 高風險", 20, "#e74c3c")
    MEDIUM = ("🟠 中風險", 10, "#f39c12")
    LOW = ("🟡 低風險", 5, "#f1c40f")
    INFO = ("🔵 提醒", 0, "#3498db")
    CUSTOM = ("🟣 自訂監測", 10, "#9b59b6")
    
    @property
    def label(self) -> str:
        return self.value[0]
    
    @property
    def score_deduction(self) -> int:
        return self.value[1]
    
    @property
    def color(self) -> str:
        return self.value[2]


@dataclass
class Issue:
    """審查問題資料類別"""
    severity: Severity
    category: str
    content: str
    suggestion: str
    legal_basis: str = ""
    keywords: List[str] = field(default_factory=list)
    rule_id: str = ""
    
    def to_dict(self) -> dict:
        """轉換為字典格式"""
        return {
            "severity": self.severity.name,
            "severity_label": self.severity.label,
            "category": self.category,
            "content": self.content,
            "suggestion": self.suggestion,
            "legal_basis": self.legal_basis,
            "keywords": self.keywords,
            "rule_id": self.rule_id
        }


@dataclass
class AuditResult:
    """審查結果資料類別"""
    issues: List[Issue]
    score: int
    timestamp: str
    budget: int
    source: str
    text_length: int
    
    @property
    def critical_count(self) -> int:
        """嚴重問題數量 (CRITICAL)"""
        return sum(1 for i in self.issues if i.severity == Severity.CRITICAL)
    
    @property
    def high_count(self) -> int:
        """高風險問題數量 (HIGH)"""
        return sum(1 for i in self.issues if i.severity == Severity.HIGH)
    
    @property
    def medium_count(self) -> int:
        """中風險問題數量 (MEDIUM)"""
        return sum(1 for i in self.issues if i.severity == Severity.MEDIUM)
    
    @property
    def low_count(self) -> int:
        """低風險問題數量 (LOW + INFO)"""
        return sum(1 for i in self.issues if i.severity in [Severity.LOW, Severity.INFO])
    
    @property
    def is_compliant(self) -> bool:
        """是否合規 (分數 >= 80)"""
        return self.score >= 80
    
    def to_dict(self) -> dict:
        """轉換為字典格式"""
        return {
            "timestamp": self.timestamp,
            "budget": self.budget,
            "score": self.score,
            "source": self.source,
            "text_length": self.text_length,
            "issue_count": len(self.issues),
            "critical_count": self.critical_count,
            "high_count": self.high_count,
            "medium_count": self.medium_count,
            "low_count": self.low_count,
            "issues": [issue.to_dict() for issue in self.issues]
        }
    
    @classmethod
    def empty(cls, budget: int = 0) -> "AuditResult":
        """建立空的審查結果"""
        return cls(
            issues=[],
            score=0,
            timestamp=datetime.now().isoformat(),
            budget=budget,
            source="",
            text_length=0
        )


@dataclass
class RulePattern:
    """規則模式資料類別 (預編譯版本)"""
    id: str
    name: str
    pattern: Pattern[str]
    severity: Severity
    category: str
    suggestion: str
    legal_basis: str = ""
    budget_threshold: Optional[int] = None
    negative_pattern: Optional[Pattern[str]] = None
    
    @classmethod
    def from_dict(cls, data: dict) -> "RulePattern":
        """從字典建立 RulePattern (含正則預編譯)"""
        return cls(
            id=data["id"],
            name=data["name"],
            pattern=re.compile(data["pattern"], re.IGNORECASE),
            severity=data["severity"],
            category=data["category"],
            suggestion=data["suggestion"],
            legal_basis=data.get("legal_basis", ""),
            budget_threshold=data.get("budget_threshold"),
            negative_pattern=(
                re.compile(data["negative_pattern"], re.IGNORECASE)
                if data.get("negative_pattern") else None
            )
        )


@dataclass 
class PDFResult:
    """PDF 解析結果"""
    success: bool
    text: str = ""
    error_message: str = ""
    page_count: int = 0
    
    @classmethod
    def error(cls, message: str) -> "PDFResult":
        return cls(success=False, error_message=message)
    
    @classmethod
    def ok(cls, text: str, page_count: int) -> "PDFResult":
        return cls(success=True, text=text, page_count=page_count)


@dataclass
class CaseInfo:
    """採購案資訊"""
    case_number: str = ""
    case_name: str = ""
    department: str = ""  # 交貨地點
    contact_phone: str = ""
    delivery_days: str = "30"
    warranty_years: str = "1"
    # 請購單位資訊
    requesting_unit: str = ""  # 請購單位
    requester_name: str = ""   # 請購人/計畫主持人
    unit_supervisor: str = ""  # 單位主管
    unit_phone: str = ""       # 分機
    
    def is_complete(self) -> bool:
        """檢查必要欄位是否完整"""
        return bool(self.case_number and self.case_name)
