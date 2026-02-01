import customtkinter as ctk
from pathlib import Path
from PIL import Image, ImageTk
from models.template import DiplomaTemplate
from models.participant import Participant


class PreviewPanel(ctk.CTkFrame):
    """Панель предпросмотра диплома (только для просмотра, без редактирования)"""

    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self._create_widgets()
        self._draw_empty_state()

    def _create_widgets(self):
        title = ctk.CTkLabel(self, text="Предпросмотр диплома (A4)", font=("Arial", 14, "bold"))
        title.pack(pady=(10, 5))

        self.canvas = ctk.CTkCanvas(
            self,
            bg="white",
            width=420,
            height=595,
            highlightthickness=1,
            highlightbackground="#ccc"
        )
        self.canvas.pack(fill="both", expand=True, padx=20, pady=10)

    def _draw_empty_state(self):
        self.canvas.delete("all")
        self.canvas.create_rectangle(20, 20, 400, 575, outline="#999", width=2, dash=(4, 2))
        self.canvas.create_text(
            210, 297,
            text="Диплом без фона\n(выберите фон или откройте редактор шаблона)",
            fill="#888",
            font=("Helvetica", 14),
            justify="center"
        )

    def update_preview(self, template: DiplomaTemplate, participant: Participant = None):
        """Обновить предпросмотр с данными участника"""
        self.canvas.delete("all")

        # Фон
        has_background = template.background_path and Path(template.background_path).exists()
        if has_background:
            try:
                img = Image.open(template.background_path)
                if img.mode != "RGB":
                    img = img.convert("RGB")
                img.thumbnail((400, 575), Image.Resampling.LANCZOS)
                self.photo = ImageTk.PhotoImage(img)
                self.canvas.create_image(210, 297, image=self.photo)
            except:
                has_background = False

        if not has_background:
            self.canvas.create_rectangle(20, 20, 400, 575, outline="#666", width=2, fill="#f9f9f9")

        # Данные для отображения
        if participant:
            preview_data = {
                "competition_name": participant.competition_name or "Всероссийский конкурс",
                "name": participant.name or "Иван Петров",
                "position": participant.position or "1 место",
                "date": participant.date or "15 мая 2024",
                "nomination": participant.nomination or ""
            }
        else:
            preview_data = {
                "competition_name": "Всероссийский конкурс",
                "name": "Иван Петров",
                "position": "1 место",
                "date": "15 мая 2024",
                "nomination": "Лучший проект"
            }

        # Масштабирование координат
        scale_x = 420 / template.width
        scale_y = 595 / template.height

        # Текстовые поля
        for field in template.fields:
            value = preview_data.get(field.name.lower(), preview_data.get(field.name, f"[{field.name}]"))
            x_canvas = field.x * scale_x
            y_canvas = field.y * scale_y

            # Определяем жирность шрифта
            weight = "bold" if "Bold" in field.font_name else "normal"
            size_preview = max(8, int(field.font_size * 0.6))

            self.canvas.create_text(
                x_canvas + 20,  # небольшой отступ слева
                y_canvas,
                text=value,
                anchor="sw",
                font=("Helvetica", size_preview, weight),
                fill="#000"
            )