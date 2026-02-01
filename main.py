# main.py — модифицированная версия
import customtkinter as ctk
from pathlib import Path
import sys


# Автоматическая генерация фонов ПЕРЕД запуском UI
def auto_generate_backgrounds():
    assets_dir = Path(__file__).parent / "assets" / "templates"
    bg_files = [
        assets_dir / "gold_preview.jpg",
        assets_dir / "modern_preview.jpg",
        assets_dir / "school_preview.jpg",
    ]

    # Проверяем, существуют ли ВСЕ фоны
    if all(f.exists() for f in bg_files):
        return assets_dir  # Фоны уже есть

    # Генерируем фоны
    try:
        from PIL import Image, ImageDraw
        assets_dir.mkdir(parents=True, exist_ok=True)

        # Генерация золотого фона
        img = Image.new("RGB", (2480, 3508), "#f5f0e1")
        draw = ImageDraw.Draw(img)
        draw.rectangle([40, 40, 2440, 3468], outline="#d4af37", width=80)
        img.save(assets_dir / "gold_preview.jpg", dpi=(300, 300))

        # Генерация современного фона
        img = Image.new("RGB", (2480, 3508), "#ffffff")
        draw = ImageDraw.Draw(img)
        draw.line([744, 526, 1736, 526], fill="#e0e0e0", width=2)
        draw.line([744, 2982, 1736, 2982], fill="#e0e0e0", width=2)
        img.save(assets_dir / "modern_preview.jpg", dpi=(300, 300))

        # Генерация школьного фона
        img = Image.new("RGB", (2480, 3508), "#e3f2fd")
        draw = ImageDraw.Draw(img)
        # Звёзды
        for x, y in [(500, 400), (1200, 300), (2000, 500), (800, 800), (1800, 700)]:
            draw.line([(x - 15, y), (x + 15, y)], fill="#ffeb3b", width=3)
            draw.line([(x, y - 15), (x, y + 15)], fill="#ffeb3b", width=3)
        img.save(assets_dir / "school_stars.png", dpi=(300, 300))

        print("✅ Фоновые изображения сгенерированы автоматически")
        return assets_dir

    except Exception as e:
        print(f"⚠️ Не удалось сгенерировать фоны: {e}")
        return None


# Генерируем фоны до запуска интерфейса
ASSETS_DIR = auto_generate_backgrounds()

from ui.main_window import MainWindow


def main():
    ctk.set_appearance_mode("system")
    ctk.set_default_color_theme("blue")

    app = MainWindow(assets_dir=ASSETS_DIR)  # Передаём папку с фонами
    app.mainloop()


if __name__ == "__main__":
    main()