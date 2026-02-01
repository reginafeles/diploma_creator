import json
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import List, Dict, Optional
from config import CONFIG  # ← ИМПОРТИРУЕМ КОНФИГ В НАЧАЛЕ ФАЙЛА

# Импорт валидации в локальной области видимости чтобы избежать циклических зависимостей
try:
    from models.validation import ValidationResult, ValidationSeverity
except ImportError:
    # Фолбэк для случаев когда validation.py ещё не создан
    class ValidationResult:
        def __init__(self, severity, message, field=None, row=None):
            self.severity = severity
            self.message = message
            self.field = field
            self.row = row


    class ValidationSeverity:
        INFO = "info"
        WARNING = "warning"
        ERROR = "error"
        CRITICAL = "critical"


@dataclass
class TemplateField:
    """Текстовое поле шаблона диплома"""
    name: str
    x: float
    y: float
    font_size: int = 24
    font_name: str = "Helvetica-Bold"
    color: tuple = (0.0, 0.0, 0.0)  # RGB в диапазоне 0.0-1.0
    alignment: str = "left"  # left, center, right


@dataclass
class DiplomaTemplate:
    """Модель шаблона диплома"""
    name: str
    background_path: str = ""
    width: float = 595  # A4 width in points (210mm)
    height: float = 842  # A4 height in points (297mm)
    fields: List[TemplateField] = None

    def __post_init__(self):
        if self.fields is None:
            self.fields = []

    def to_dict(self) -> Dict:
        """Преобразовать шаблон в словарь для сохранения в JSON"""
        data = asdict(self)
        data["fields"] = [asdict(field) for field in self.fields]
        return data

    @classmethod
    def from_dict(cls, Dict) -> "DiplomaTemplate":
        """Создать шаблон из словаря (загрузка из JSON)"""
        fields = [TemplateField(**field) for field in data.get("fields", [])]
        return cls(**{**data, "fields": fields})

    def save(self, path: Path):
        """Сохранить шаблон в JSON-файл"""
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, ensure_ascii=False, indent=2)

    @classmethod
    def load(cls, path: Path) -> "DiplomaTemplate":
        """Загрузить шаблон из JSON-файла"""
        with open(path, "r", encoding="utf-8") as f:
            return cls.from_dict(json.load(f))

    @staticmethod
    def _get_project_root() -> Path:
        """
        Определить корневую папку проекта (где лежит этот файл).
        Работает независимо от того, откуда запущено приложение.
        """
        # Текущий файл: .../diploma_generator/models/template.py
        current_file = Path(__file__).resolve()
        # Поднимаемся на 2 уровня вверх: .../diploma_generator/
        return current_file.parent.parent

    @staticmethod
    def _get_background_path(preset_name: str) -> str:
        """Автоматически определить путь к фоновому изображению"""
        # Получаем путь из конфига (без хардкода!)
        bg_filename = CONFIG.PRESET_BACKGROUNDS.get(preset_name, "")
        if not bg_filename:
            return ""

        bg_path = CONFIG.TEMPLATES_DIR / bg_filename

        return str(bg_path.absolute()) if bg_path.exists() else ""

    # ==================== 3 ГОТОВЫХ ШАБЛОНА С АВТОМАТИЧЕСКИМ ФОНОМ ====================

    @staticmethod
    def _preset_gold() -> "DiplomaTemplate":
        """
        🥇 ЗОЛОТОЙ — классический элегантный диплом
        Стиль: официальный, симметричный, с золотыми акцентами
        Использование: государственные награды, престижные конкурсы, олимпиады
        """
        return DiplomaTemplate(
            name="Золотой (официальный)",
            background_path=DiplomaTemplate._get_background_path("gold"),
            fields=[
                # Верхняя надпись "НАГРАЖДАЕТСЯ"
                TemplateField(
                    name="header",
                    x=297.5,  # центр A4 (595 / 2)
                    y=180,
                    font_size=20,
                    font_name="Helvetica-Bold",
                    color=(0.3, 0.3, 0.3),  # тёмно-серый
                    alignment="center"
                ),
                # Имя участника (крупно, центр)
                TemplateField(
                    name="name",
                    x=297.5,
                    y=260,
                    font_size=42,
                    font_name="Helvetica-Bold",
                    color=(0.0, 0.0, 0.0),  # чёрный
                    alignment="center"
                ),
                # Текст "за занятое ... место"
                TemplateField(
                    name="achievement",
                    x=297.5,
                    y=320,
                    font_size=24,
                    font_name="Helvetica",
                    color=(0.4, 0.4, 0.4),  # серый
                    alignment="center"
                ),
                # Номинация (курсив)
                TemplateField(
                    name="nomination",
                    x=297.5,
                    y=370,
                    font_size=22,
                    font_name="Helvetica-Oblique",
                    color=(0.2, 0.2, 0.2),  # тёмно-серый
                    alignment="center"
                ),
                # Название конкурса
                TemplateField(
                    name="competition_name",
                    x=297.5,
                    y=440,
                    font_size=28,
                    font_name="Helvetica-Bold",
                    color=(0.1, 0.1, 0.1),  # почти чёрный
                    alignment="center"
                ),
                # Дата и место проведения
                TemplateField(
                    name="date",
                    x=297.5,
                    y=520,
                    font_size=18,
                    font_name="Helvetica",
                    color=(0.5, 0.5, 0.5),  # средний серый
                    alignment="center"
                ),
                # Подпись (левая) — Директор
                TemplateField(
                    name="signature_left",
                    x=120,
                    y=620,
                    font_size=16,
                    font_name="Helvetica",
                    color=(0.0, 0.0, 0.0),
                    alignment="left"
                ),
                # Подпись (правая) — Оргкомитет
                TemplateField(
                    name="signature_right",
                    x=475,
                    y=620,
                    font_size=16,
                    font_name="Helvetica",
                    color=(0.0, 0.0, 0.0),
                    alignment="right"
                )
            ]
        )

    @staticmethod
    def _preset_modern() -> "DiplomaTemplate":
        """
        🖥️ СОВРЕМЕННЫЙ — минималистичный дизайн
        Стиль: чистые линии, левостороннее выравнивание, профессиональный
        Использование: IT-конкурсы, стартап-хакатоны, корпоративные мероприятия
        """
        return DiplomaTemplate(
            name="Современный (минимализм)",
            background_path=DiplomaTemplate._get_background_path("modern"),
            fields=[
                # Заголовок "СЕРТИФИКАТ УЧАСТИЯ"
                TemplateField(
                    name="header",
                    x=80,
                    y=150,
                    font_size=26,
                    font_name="Helvetica-Bold",
                    color=(0.2, 0.2, 0.2),
                    alignment="left"
                ),
                # Имя участника
                TemplateField(
                    name="name",
                    x=80,
                    y=240,
                    font_size=38,
                    font_name="Helvetica-Bold",
                    color=(0.0, 0.0, 0.0),
                    alignment="left"
                ),
                # Текст достижения
                TemplateField(
                    name="achievement",
                    x=80,
                    y=300,
                    font_size=20,
                    font_name="Helvetica",
                    color=(0.4, 0.4, 0.4),
                    alignment="left"
                ),
                # Горизонтальная линия-разделитель (визуально рисуется в pdf_generator)
                TemplateField(
                    name="divider",
                    x=80,
                    y=360,
                    font_size=16,
                    font_name="Helvetica",
                    color=(0.8, 0.8, 0.8),
                    alignment="left"
                ),
                # Номинация
                TemplateField(
                    name="nomination",
                    x=80,
                    y=410,
                    font_size=20,
                    font_name="Helvetica-Bold",
                    color=(0.3, 0.3, 0.3),
                    alignment="left"
                ),
                # Конкурс
                TemplateField(
                    name="competition_name",
                    x=80,
                    y=450,
                    font_size=18,
                    font_name="Helvetica",
                    color=(0.5, 0.5, 0.5),
                    alignment="left"
                ),
                # Дата
                TemplateField(
                    name="date",
                    x=80,
                    y=500,
                    font_size=16,
                    font_name="Helvetica",
                    color=(0.6, 0.6, 0.6),
                    alignment="left"
                ),
                # Место для QR-кода (условное)
                TemplateField(
                    name="qr_code",
                    x=450,
                    y=650,
                    font_size=10,
                    font_name="Helvetica",
                    color=(0.7, 0.7, 0.7),
                    alignment="right"
                )
            ]
        )

    @staticmethod
    def _preset_school() -> "DiplomaTemplate":
        """
        🎒 ШКОЛЬНЫЙ — яркий и дружелюбный
        Стиль: крупные шрифты, центрированный текст, позитивный тон
        Использование: детские конкурсы, школьные олимпиады, фестивали
        """
        return DiplomaTemplate(
            name="Школьный (детский)",
            background_path=DiplomaTemplate._get_background_path("school"),
            fields=[
                # Верхняя радостная надпись
                TemplateField(
                    name="header",
                    x=297.5,
                    y=160,
                    font_size=28,
                    font_name="Helvetica-Bold",
                    color=(0.0, 0.4, 0.8),  # синий
                    alignment="center"
                ),
                # Имя участника (очень крупно, красный акцент)
                TemplateField(
                    name="name",
                    x=297.5,
                    y=250,
                    font_size=48,
                    font_name="Helvetica-Bold",
                    color=(0.9, 0.2, 0.2),  # красный
                    alignment="center"
                ),
                # "Лучший результат в номинации"
                TemplateField(
                    name="achievement",
                    x=297.5,
                    y=320,
                    font_size=26,
                    font_name="Helvetica",
                    color=(0.0, 0.0, 0.0),  # чёрный
                    alignment="center"
                ),
                # Номинация (крупно, зелёный)
                TemplateField(
                    name="nomination",
                    x=297.5,
                    y=380,
                    font_size=30,
                    font_name="Helvetica-Bold",
                    color=(0.0, 0.6, 0.0),  # зелёный
                    alignment="center"
                ),
                # Название конкурса
                TemplateField(
                    name="competition_name",
                    x=297.5,
                    y=460,
                    font_size=24,
                    font_name="Helvetica-Bold",
                    color=(0.3, 0.3, 0.3),
                    alignment="center"
                ),
                # Дата
                TemplateField(
                    name="date",
                    x=297.5,
                    y=530,
                    font_size=20,
                    font_name="Helvetica",
                    color=(0.5, 0.5, 0.5),
                    alignment="center"
                ),
                # Подпись директора
                TemplateField(
                    name="signature",
                    x=297.5,
                    y=630,
                    font_size=18,
                    font_name="Helvetica-Oblique",
                    color=(0.0, 0.0, 0.0),
                    alignment="center"
                )
            ]
        )

    @staticmethod
    def get_preset(name: str) -> "DiplomaTemplate":
        """
        Получить готовый шаблон по имени или ключевому слову.

        Поддерживаемые имена:
        - "gold", "золотой", "официальный" → Золотой шаблон
        - "modern", "современный", "минимализм" → Современный шаблон
        - "school", "школьный", "детский" → Школьный шаблон

        Возвращает: шаблон с автоматически подставленным фоном (если файл существует)
        """
        # Нормализуем имя для поиска
        name_lower = name.lower().strip()

        # Определяем какой пресет нужен
        if "gold" in name_lower or "золот" in name_lower or "офиц" in name_lower:
            return DiplomaTemplate._preset_gold()
        elif "modern" in name_lower or "соврем" in name_lower or "миним" in name_lower:
            return DiplomaTemplate._preset_modern()
        elif "school" in name_lower or "школ" in name_lower or "детск" in name_lower:
            return DiplomaTemplate._preset_school()
        else:
            # По умолчанию — золотой шаблон
            return DiplomaTemplate._preset_gold()

    @staticmethod
    def get_preset_names() -> List[tuple[str, str]]:
        """
        Получить список доступных пресетов для отображения в интерфейсе.

        Возвращает: список кортежей [(отображаемое_имя, ключ_пресета), ...]
        """
        return [
            ("🥇 Золотой (официальный)", "gold"),
            ("🖥️ Современный (минимализм)", "modern"),
            ("🎒 Школьный (детский)", "school")
        ]

    # ==================== ВАЛИДАЦИЯ ШАБЛОНА ====================

    def validate(self) -> List[ValidationResult]:
        """
        Проверить корректность шаблона перед генерацией дипломов.

        Возвращает: список результатов проверки (ошибки, предупреждения)
        """
        results = []

        # Проверка фона (если указан путь)
        if self.background_path:
            bg_path = Path(self.background_path)
            if not bg_path.exists():
                results.append(ValidationResult(
                    severity=ValidationSeverity.WARNING,
                    message=f"Фоновое изображение не найдено: {bg_path.name}",
                    field="background_path"
                ))
            elif not bg_path.is_file():
                results.append(ValidationResult(
                    severity=ValidationSeverity.ERROR,
                    message=f"Указанный путь не является файлом: {bg_path.name}",
                    field="background_path"
                ))
            elif bg_path.stat().st_size == 0:
                results.append(ValidationResult(
                    severity=ValidationSeverity.ERROR,
                    message="Фоновое изображение пустое (0 байт)",
                    field="background_path"
                ))
            elif bg_path.stat().st_size > 10 * 1024 * 1024:  # 10 МБ
                results.append(ValidationResult(
                    severity=ValidationSeverity.WARNING,
                    message=f"Фоновое изображение очень большое ({bg_path.stat().st_size // 1024 // 1024} МБ) — может замедлить генерацию",
                    field="background_path"
                ))

        # Проверка наличия полей
        if not self.fields:
            results.append(ValidationResult(
                severity=ValidationSeverity.CRITICAL,
                message="В шаблоне отсутствуют текстовые поля",
                field="fields"
            ))

        # Проверка каждого поля
        for idx, field in enumerate(self.fields):
            # Проверка координат по X
            if field.x < 0:
                results.append(ValidationResult(
                    severity=ValidationSeverity.ERROR,
                    message=f"Поле '{field.name}': X-координата отрицательная ({field.x:.0f})",
                    field="x",
                    row=idx + 1
                ))
            elif field.x > self.width:
                results.append(ValidationResult(
                    severity=ValidationSeverity.WARNING,
                    message=f"Поле '{field.name}': X-координата выходит за правую границу диплома ({field.x:.0f} > {self.width:.0f})",
                    field="x",
                    row=idx + 1
                ))

            # Проверка координат по Y
            if field.y < 0:
                results.append(ValidationResult(
                    severity=ValidationSeverity.ERROR,
                    message=f"Поле '{field.name}': Y-координата отрицательная ({field.y:.0f})",
                    field="y",
                    row=idx + 1
                ))
            elif field.y > self.height:
                results.append(ValidationResult(
                    severity=ValidationSeverity.WARNING,
                    message=f"Поле '{field.name}': Y-координата выходит за нижнюю границу диплома ({field.y:.0f} > {self.height:.0f})",
                    field="y",
                    row=idx + 1
                ))

            # Проверка размера шрифта
            if field.font_size < 6:
                results.append(ValidationResult(
                    severity=ValidationSeverity.WARNING,
                    message=f"Поле '{field.name}': слишком мелкий шрифт ({field.font_size}pt) — может быть нечитаемым",
                    field="font_size",
                    row=idx + 1
                ))
            elif field.font_size > 120:
                results.append(ValidationResult(
                    severity=ValidationSeverity.WARNING,
                    message=f"Поле '{field.name}': слишком крупный шрифт ({field.font_size}pt) — может не поместиться",
                    field="font_size",
                    row=idx + 1
                ))

            # Проверка цвета
            if len(field.color) != 3:
                results.append(ValidationResult(
                    severity=ValidationSeverity.ERROR,
                    message=f"Поле '{field.name}': цвет должен быть кортежем из 3 значений (RGB)",
                    field="color",
                    row=idx + 1
                ))
            else:
                for i, v in enumerate(field.color):
                    if v < 0.0 or v > 1.0:
                        # Возможно, цвет в диапазоне 0-255 — предупредим
                        if v > 1.0 and v <= 255.0:
                            results.append(ValidationResult(
                                severity=ValidationSeverity.WARNING,
                                message=f"Поле '{field.name}': цвет, вероятно, в диапазоне 0-255 ({field.color}). Ожидается 0.0-1.0",
                                field="color",
                                row=idx + 1
                            ))
                        else:
                            results.append(ValidationResult(
                                severity=ValidationSeverity.ERROR,
                                message=f"Поле '{field.name}': недопустимое значение цвета ({v})",
                                field="color",
                                row=idx + 1
                            ))
                        break

        return results