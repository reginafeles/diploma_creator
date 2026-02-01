from dataclasses import dataclass
from enum import Enum
from typing import List, Optional


class ValidationSeverity(Enum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


@dataclass
class ValidationResult:
    """Результат одной проверки"""
    severity: ValidationSeverity
    message: str
    field: Optional[str] = None
    row: Optional[int] = None

    def __str__(self):
        prefix = {
            ValidationSeverity.INFO: "ℹ️",
            ValidationSeverity.WARNING: "⚠️",
            ValidationSeverity.ERROR: "❌",
            ValidationSeverity.CRITICAL: "🔥"
        }
        location = f" [строка {self.row}]" if self.row else ""
        return f"{prefix[self.severity]} {self.message}{location}"


@dataclass
class ValidationReport:
    """Сводный отчёт по всем проверкам"""
    results: List[ValidationResult]

    @property
    def has_errors(self) -> bool:
        return any(r.severity in (ValidationSeverity.ERROR, ValidationSeverity.CRITICAL) for r in self.results)

    @property
    def has_warnings(self) -> bool:
        return any(r.severity == ValidationSeverity.WARNING for r in self.results)

    def get_summary(self) -> str:
        errors = len([r for r in self.results if r.severity in (ValidationSeverity.ERROR, ValidationSeverity.CRITICAL)])
        warnings = len([r for r in self.results if r.severity == ValidationSeverity.WARNING])
        return f"Ошибок: {errors}, Предупреждений: {warnings}"

    def __str__(self):
        return "\n".join(str(r) for r in self.results)