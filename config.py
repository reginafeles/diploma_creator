"""
Конфигурационный файл проекта — все настройки в одном месте.
Изменяйте параметры здесь, не трогая остальные модули.
"""
from pathlib import Path
from dataclasses import dataclass, field
from typing import Dict, Tuple, List


# ==================== ГЛОБАЛЬНЫЕ ПУТИ ====================
@dataclass
class PathsConfig:
    """Конфигурация путей к ресурсам проекта"""

    # Корневая папка проекта (автоопределение)
    PROJECT_ROOT: Path = field(default_factory=lambda: Path(__file__).parent)

    # Папка с фоновыми изображениями для шаблонов
    TEMPLATES_DIR: Path = field(default_factory=lambda: Path(__file__).parent / "assets"/"templates")

    # Папка для сохранения сгенерированных дипломов (по умолчанию)
    DEFAULT_OUTPUT_DIR: Path = field(default_factory=lambda: Path(__file__).parent / "output")

    # Папка для автосохранения шаблонов
    AUTO_SAVE_DIR: Path = field(default_factory=lambda: Path(__file__).parent / "autosave")

    def __post_init__(self):
        # Создаём папки при инициализации (если не существуют)
        for folder in [self.TEMPLATES_DIR, self.DEFAULT_OUTPUT_DIR, self.AUTO_SAVE_DIR]:
            folder.mkdir(parents=True, exist_ok=True)


# ==================== ШАБЛОНЫ И ФОНЫ ====================
@dataclass
class TemplatesConfig:
    """Конфигурация готовых шаблонов и фонов"""

    # Маппинг: имя пресета → имя файла фона в папке TEMPLATES_DIR
    PRESET_BACKGROUNDS: Dict[str, str] = field(default_factory=lambda: {
        "gold": "gold_preview.jpg",  # ← МЕНЯЙТЕ ИМЕНА ФАЙЛОВ ЗДЕСЬ
        "modern": "modern_preview.jpg",  # ← МЕНЯЙТЕ ИМЕНА ФАЙЛОВ ЗДЕСЬ
        "school": "school_preview.jpg"  # ← МЕНЯЙТЕ ИМЕНА ФАЙЛОВ ЗДЕСЬ
    })

    # Размеры диплома (ширина, высота в пунктах)
    DIPLOMA_SIZE_A4: Tuple[float, float] = (595.0, 842.0)  # Стандартный А4

    # Альтернативные форматы (для будущего расширения)
    DIPLOMA_SIZE_A5: Tuple[float, float] = (420.0, 595.0)
    DIPLOMA_SIZE_US_LETTER: Tuple[float, float] = (612.0, 792.0)

    # Текстовые константы по умолчанию для полей
    DEFAULT_TEXT: Dict[str, Dict[str, str]] = field(default_factory=lambda: {
        "header": {
            "gold": "НАГРАЖДАЕТСЯ",
            "modern": "СЕРТИФИКАТ УЧАСТИЯ",
            "school": "ПОЗДРАВЛЯЕМ С ПОБЕДОЙ!"
        },
        "achievement": {
            "gold": "за занятое {} место",
            "modern": "за {} место в конкурсе",
            "school": "за лучший результат в номинации"
        },
        "signature": {
            "gold_left": "Директор",
            "gold_right": "Председатель оргкомитета",
            "modern": "Оргкомитет",
            "school": "Директор школы"
        }
    })


# ==================== ЦВЕТОВЫЕ СХЕМЫ ====================
@dataclass
class ColorsConfig:
    """Цветовые схемы для шаблонов (RGB в диапазоне 0.0-1.0)"""

    # Золотой шаблон
    GOLD: Dict[str, Tuple[float, float, float]] = field(default_factory=lambda: {
        "header": (0.3, 0.3, 0.3),  # тёмно-серый
        "name": (0.0, 0.0, 0.0),  # чёрный
        "achievement": (0.4, 0.4, 0.4),  # серый
        "nomination": (0.2, 0.2, 0.2),  # тёмно-серый
        "competition": (0.1, 0.1, 0.1),  # почти чёрный
        "date": (0.5, 0.5, 0.5),  # средний серый
        "signature": (0.0, 0.0, 0.0)  # чёрный
    })

    # Современный шаблон
    MODERN: Dict[str, Tuple[float, float, float]] = field(default_factory=lambda: {
        "header": (0.2, 0.2, 0.2),
        "name": (0.0, 0.0, 0.0),
        "achievement": (0.4, 0.4, 0.4),
        "nomination": (0.3, 0.3, 0.3),
        "competition": (0.5, 0.5, 0.5),
        "date": (0.6, 0.6, 0.6),
        "divider": (0.8, 0.8, 0.8)
    })

    # Школьный шаблон
    SCHOOL: Dict[str, Tuple[float, float, float]] = field(default_factory=lambda: {
        "header": (0.0, 0.4, 0.8),  # синий
        "name": (0.9, 0.2, 0.2),  # красный
        "achievement": (0.0, 0.0, 0.0),  # чёрный
        "nomination": (0.0, 0.6, 0.0),  # зелёный
        "competition": (0.3, 0.3, 0.3),
        "date": (0.5, 0.5, 0.5),
        "signature": (0.0, 0.0, 0.0)
    })


# ==================== ВАЛИДАЦИЯ ====================
@dataclass
class ValidationConfig:
    """Параметры валидации данных"""

    # Ограничения для имён участников
    MAX_NAME_LENGTH: int = 60  # Макс. длина имени в символах
    MIN_NAME_LENGTH: int = 2  # Мин. длина имени

    # Ограничения для шрифтов
    MIN_FONT_SIZE: int = 6  # Мин. размер шрифта (пт)
    MAX_FONT_SIZE: int = 120  # Макс. размер шрифта (пт)

    # Ограничения для фоновых изображений
    MAX_BACKGROUND_SIZE_MB: int = 15  # Макс. размер фона в МБ
    MIN_BACKGROUND_WIDTH: int = 1000  # Мин. ширина фона в пикселях
    MIN_BACKGROUND_HEIGHT: int = 1400  # Мин. высота фона в пикселях

    # Проверка дубликатов
    CHECK_DUPLICATES: bool = True  # Проверять дубликаты имён


# ==================== ВЫХОДНЫЕ ФАЙЛЫ ====================
@dataclass
class OutputConfig:
    """Настройки генерации выходных файлов"""

    # Шаблон имени файла диплома
    # Доступные плейсхолдеры: {index}, {name}, {position}, {competition_name}
    FILENAME_PATTERN: str = "diploma_{index:03d}_{name}.pdf"

    # Имя файла для лога ошибок
    ERROR_LOG_FILENAME: str = "errors_log.txt"

    # Формат даты в логе ошибок
    ERROR_LOG_DATE_FORMAT: str = "%Y-%m-%d %H:%M:%S"

    # Экспорт в архив после генерации
    CREATE_ZIP_ARCHIVE: bool = True
    ZIP_FILENAME_PATTERN: str = "diplomas_{date}.zip"


# ==================== ДАННЫЕ УЧАСТНИКОВ ====================
@dataclass
class DataConfig:
    """Конфигурация обработки данных участников"""

    # Маппинг русских названий колонок → внутренние ключи
    COLUMN_MAPPING: Dict[str, str] = field(default_factory=lambda: {
        # Имя участника
        "фио": "name",
        "имя": "name",
        "фамилия": "name",
        "участник": "name",
        "студент": "name",
        "ребёнок": "name",

        # Место/позиция
        "место": "position",
        "позиция": "position",
        "результат": "position",
        "баллы": "position",

        # Номинация
        "номинация": "nomination",
        "категория": "nomination",
        "направление": "nomination",

        # Название конкурса
        "конкурс": "competition_name",
        "олимпиада": "competition_name",
        "фестиваль": "competition_name",
        "мероприятие": "competition_name",
        "название конкурса": "competition_name",

        # Дата
        "дата": "date",
        "дата выдачи": "date",
        "дата проведения": "date"
    })

    # Значения по умолчанию для пустых полей
    DEFAULT_VALUES: Dict[str, str] = field(default_factory=lambda: {
        "name": "Участник",
        "position": "участник",
        "nomination": "Основная номинация",
        "competition_name": "Конкурс",
        "date": "2024 год"
    })

    # Кодировки для CSV (первая успешная будет использована)
    CSV_ENCODINGS: List[str] = field(default_factory=lambda: ["utf-8", "cp1251", "cp866"])


# ==================== ИНТЕРФЕЙС ПОЛЬЗОВАТЕЛЯ ====================
@dataclass
class UIConfig:
    """Настройки пользовательского интерфейса"""

    # Размеры основного окна
    WINDOW_WIDTH: int = 950
    WINDOW_HEIGHT: int = 750
    MIN_WINDOW_WIDTH: int = 800
    MIN_WINDOW_HEIGHT: int = 600

    # Цветовые темы
    THEME: str = "blue"  # blue, green, dark-blue

    # Текстовые сообщения
    STATUS_READY: str = "✅ Готово! Выберите шаблон или загрузите участников."
    STATUS_NO_PARTICIPANTS: str = "⚠️ Список участников пуст. Загрузите CSV/Excel файл."

    # Горячие клавиши (коды клавиш tkinter)
    SHORTCUTS: Dict[str, str] = field(default_factory=lambda: {
        "load_participants": "<Control-o>",
        "generate": "<Control-p>",
        "save_template": "<Control-s>",
        "open_editor": "<Control-e>"
    })


# ==================== ГЛАВНЫЙ КОНФИГ ====================
@dataclass
class AppConfig:
    """Главный конфигурационный класс — точка входа для всех модулей"""

    paths: PathsConfig = field(default_factory=PathsConfig)
    templates: TemplatesConfig = field(default_factory=TemplatesConfig)
    colors: ColorsConfig = field(default_factory=ColorsConfig)
    validation: ValidationConfig = field(default_factory=ValidationConfig)
    output: OutputConfig = field(default_factory=OutputConfig)
    data: DataConfig = field(default_factory=DataConfig)
    ui: UIConfig = field(default_factory=UIConfig)

    # Удобные свойства для быстрого доступа
    @property
    def TEMPLATES_DIR(self) -> Path:
        return self.paths.TEMPLATES_DIR

    @property
    def PRESET_BACKGROUNDS(self) -> Dict[str, str]:
        return self.templates.PRESET_BACKGROUNDS

    @property
    def DIPLOMA_SIZE(self) -> Tuple[float, float]:
        return self.templates.DIPLOMA_SIZE_A4


# ==================== ГЛОБАЛЬНЫЙ ЭКЗЕМПЛЯР КОНФИГА ====================
CONFIG = AppConfig()