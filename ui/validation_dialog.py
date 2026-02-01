import customtkinter as ctk
from models.validation import ValidationReport, ValidationSeverity


class ValidationDialog(ctk.CTkToplevel):
    """Модальное окно с результатами валидации"""

    def __init__(self, parent, report: ValidationReport, title: str = "Результаты проверки"):
        super().__init__(parent)
        self.title(title)
        self.geometry("600x450")
        self.report = report
        self.result = False  # False = отмена, True = продолжить несмотря на предупреждения

        # Центрирование
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() // 2) - (self.winfo_width() // 2)
        y = parent.winfo_y() + (parent.winfo_height() // 2) - (self.winfo_height() // 2)
        self.geometry(f"+{x}+{y}")

        self._create_widgets()
        self.grab_set()
        self.wait_window()

    def _create_widgets(self):
        # Заголовок с иконкой
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", padx=20, pady=15)

        if self.report.has_errors:
            color = "#d32f2f"
            icon = "❌"
            title_text = "Обнаружены ошибки"
        elif self.report.has_warnings:
            color = "#ed6c02"
            icon = "⚠️"
            title_text = "Есть предупреждения"
        else:
            color = "#2e7d32"
            icon = "✅"
            title_text = "Проверка пройдена"

        ctk.CTkLabel(
            header_frame,
            text=f"{icon} {title_text}",
            font=("Arial", 18, "bold"),
            text_color=color
        ).pack(anchor="w")

        ctk.CTkLabel(
            header_frame,
            text=self.report.get_summary(),
            font=("Arial", 12),
            text_color="#666"
        ).pack(anchor="w", pady=(5, 0))

        # Список результатов
        results_frame = ctk.CTkFrame(self)
        results_frame.pack(fill="both", expand=True, padx=20, pady=(0, 15))

        self.textbox = ctk.CTkTextbox(
            results_frame,
            wrap="word",
            font=("Consolas", 12)
        )
        self.textbox.pack(fill="both", expand=True, padx=5, pady=5)
        self.textbox.configure(state="normal")

        # Цветовая подсветка сообщений
        for result in self.report.results:
            color = {
                ValidationSeverity.INFO: "#1976d2",
                ValidationSeverity.WARNING: "#ed6c02",
                ValidationSeverity.ERROR: "#d32f2f",
                ValidationSeverity.CRITICAL: "#c62828"
            }[result.severity]

            self.textbox.insert("end", str(result) + "\n", result.severity.name)
            self.textbox.tag_config(result.severity.name, foreground=color)

        self.textbox.configure(state="disabled")

        # Кнопки
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=(0, 15))

        if self.report.has_errors:
            # Только кнопка "Исправить"
            ctk.CTkButton(
                btn_frame,
                text="Исправить ошибки",
                command=self._cancel,
                fg_color="#d32f2f",
                hover_color="#b71c1c",
                width=150
            ).pack(side="right")
        else:
            # Кнопки "Отмена" и "Продолжить"
            ctk.CTkButton(
                btn_frame,
                text="Отмена",
                command=self._cancel,
                width=100
            ).pack(side="left", padx=(0, 10))

            ctk.CTkButton(
                btn_frame,
                text="Продолжить" if self.report.has_warnings else "Сгенерировать",
                command=self._confirm,
                fg_color="#2e7d32" if not self.report.has_warnings else "#ed6c02",
                hover_color="#1b5e20" if not self.report.has_warnings else "#e65100",
                width=150
            ).pack(side="right")

    def _confirm(self):
        self.result = True
        self.destroy()

    def _cancel(self):
        self.result = False
        self.destroy()

    def get_result(self) -> bool:
        return self.result