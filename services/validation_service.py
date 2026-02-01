from pathlib import Path
from typing import List
from models.participant import Participant
from models.template import DiplomaTemplate
from models.validation import ValidationReport, ValidationResult, ValidationSeverity
from config import CONFIG  # ← ИМПОРТИРУЕМ КОНФИГ В НАЧАЛЕ ФАЙЛА


class ValidationService:
    """Сервис комплексной валидации данных перед генерацией"""

    @staticmethod
    def validate_participants(participants: List[Participant]) -> ValidationReport:
        """Валидация списка участников"""
        results = []

        if not participants:
            results.append(ValidationResult(
                severity=ValidationSeverity.CRITICAL,
                message="Список участников пуст"
            ))
            return ValidationReport(results)

        # Проверка дубликатов имён
        name_counts = {}
        for p in participants:
            name = p.name.strip().lower()
            name_counts[name] = name_counts.get(name, 0) + 1

        duplicates = {name: count for name, count in name_counts.items() if count > 1 and name}
        if duplicates:
            for name, count in duplicates.items():
                results.append(ValidationResult(
                    severity=ValidationSeverity.WARNING,
                    message=f"Обнаружено {count} участников с похожим именем: '{name}'"
                ))

        # Валидация каждого участника
        for idx, participant in enumerate(participants):
            results.extend(participant.validate(row_index=idx))

        return ValidationReport(results)

    @staticmethod
    def validate_template(template: DiplomaTemplate) -> ValidationReport:
        """Валидация шаблона"""
        results = template.validate()
        return ValidationReport(results)

    @staticmethod
    def validate_output_directory(path: Path) -> ValidationReport:
        """Валидация выходной директории"""
        results = []

        try:
            if not path.exists():
                path.mkdir(parents=True, exist_ok=True)

            # Проверка прав на запись
            test_file = path / ".write_test.tmp"
            test_file.write_text("test")
            test_file.unlink()

        except PermissionError:
            results.append(ValidationResult(
                severity=ValidationSeverity.CRITICAL,
                message=f"Нет прав на запись в директорию: {path}"
            ))
        except Exception as e:
            results.append(ValidationResult(
                severity=ValidationSeverity.CRITICAL,
                message=f"Ошибка доступа к директории: {str(e)[:100]}"
            ))

        return ValidationReport(results)

    @staticmethod
    def validate_all(participants: List[Participant], template: DiplomaTemplate, output_dir: Path) -> ValidationReport:
        """Комплексная валидация всех компонентов"""
        results = []

        # Валидация участников
        participants_report = ValidationService.validate_participants(participants)
        results.extend(participants_report.results)

        # Валидация шаблона
        template_report = ValidationService.validate_template(template)
        results.extend(template_report.results)

        # Валидация директории
        dir_report = ValidationService.validate_output_directory(output_dir)
        results.extend(dir_report.results)

        return ValidationReport(results)