from dataclasses import dataclass
from typing import Dict, Any
from models.validation import ValidationResult, ValidationSeverity


@dataclass
class Participant:
    """Модель участника конкурса"""
    name: str = ""
    position: str = ""
    nomination: str = ""
    competition_name: str = ""
    date: str = ""
    custom_fields: Dict[str, Any] = None

    def __post_init__(self):
        if self.custom_fields is None:
            self.custom_fields = {}
        # Нормализация пустых значений
        for field in ["name", "position", "competition_name", "date"]:
            if not getattr(self, field, "").strip():
                setattr(self, field, "")

    def get_field(self, key: str, default: str = "") -> str:
        """Надёжный поиск значения поля"""
        if hasattr(self, key) and getattr(self, key):
            return str(getattr(self, key)).strip()

        if key in self.custom_fields and self.custom_fields[key]:
            return str(self.custom_fields[key]).strip()

        # Поиск по альтернативным именам
        key_lower = key.lower()
        for col_name, value in self.custom_fields.items():
            col_clean = col_name.lower().replace(" ", "").replace("_", "")
            if key_lower in col_clean or col_clean in key_lower:
                return str(value).strip() if value else default

        return default

    def validate(self, row_index: int = None) -> list[ValidationResult]:
        """Валидация данных участника"""
        results = []
        row = row_index + 1 if row_index is not None else None

        # Критическая ошибка: отсутствует имя
        if not self.name.strip():
            results.append(ValidationResult(
                severity=ValidationSeverity.CRITICAL,
                message="Отсутствует имя участника",
                field="name",
                row=row
            ))

        # Ошибка: отсутствует конкурс
        if not self.competition_name.strip():
            results.append(ValidationResult(
                severity=ValidationSeverity.ERROR,
                message="Не указано название конкурса",
                field="competition_name",
                row=row
            ))

        # Предупреждение: отсутствует место/позиция
        if not self.position.strip():
            results.append(ValidationResult(
                severity=ValidationSeverity.WARNING,
                message="Не указана позиция/место (будет использовано значение по умолчанию)",
                field="position",
                row=row
            ))

        # Предупреждение: длинное имя (>40 символов)
        if len(self.name) > 40:
            results.append(ValidationResult(
                severity=ValidationSeverity.WARNING,
                message=f"Очень длинное имя ({len(self.name)} символов) — может не поместиться на дипломе",
                field="name",
                row=row
            ))

        # Информация: отсутствует номинация
        if not self.nomination.strip():
            results.append(ValidationResult(
                severity=ValidationSeverity.INFO,
                message="Не указана номинация",
                field="nomination",
                row=row
            ))

        return results