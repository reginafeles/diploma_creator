import pandas as pd
from pathlib import Path
from typing import List
from models.participant import Participant


class DataLoader:
    """Загрузка данных участников из файлов"""

    # Маппинг русских названий колонок → английские ключи
    COLUMN_MAPPING = {
        "фио": "name",
        "имя": "name",
        "фамилия": "name",
        "участник": "name",
        "место": "position",
        "позиция": "position",
        "номинация": "nomination",
        "конкурс": "competition_name",
        "название конкурса": "competition_name",
        "дата": "date",
        "дата выдачи": "date"
    }

    @staticmethod
    def load_from_csv(path: Path) -> List[Participant]:
        # Автоматическое определение кодировки
        try:
            df = pd.read_csv(path, encoding="utf-8")
        except UnicodeDecodeError:
            df = pd.read_csv(path, encoding="cp1251")  # Windows кодировка

        return DataLoader._normalize_and_convert(df)

    @staticmethod
    def load_from_excel(path: Path) -> List[Participant]:
        df = pd.read_excel(path)
        return DataLoader._normalize_and_convert(df)

    @staticmethod
    def _normalize_and_convert(df: pd.DataFrame) -> List[Participant]:
        # Нормализация имён колонок: нижний регистр, убрать пробелы
        df.columns = df.columns.str.strip().str.lower()

        # Маппинг русских названий на английские ключи
        df = df.rename(columns=DataLoader.COLUMN_MAPPING)

        participants = []
        for _, row in df.iterrows():
            # Обязательные поля с резервными вариантами
            participant_data = {
                "name": str(row.get("name", row.get("фио", ""))).strip() or "Участник",
                "position": str(row.get("position", row.get("место", ""))).strip() or "Участник",
                "nomination": str(row.get("nomination", row.get("номинация", ""))).strip() or "",
                "competition_name": str(row.get("competition_name", row.get("конкурс", "Конкурс"))).strip(),
                "date": str(row.get("date", row.get("дата", "2024 год"))).strip()
            }

            # Все остальные колонки как кастомные поля
            custom_fields = {
                                col: str(row[col]).strip()
                                for col in df.columns
                                if col not in participant_data and pd.notna(row[col]) and str(row[col]).strip()
                            } or None

            participants.append(Participant(**participant_data, custom_fields=custom_fields))

        return participants