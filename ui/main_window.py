import customtkinter as ctk
from pathlib import Path
from tkinter import filedialog, messagebox
import threading
import time

from services.pdf_generator import PDFGenerator
from services.data_loader import DataLoader
from services.validation_service import ValidationService
from models.template import DiplomaTemplate
from models.participant import Participant
from ui.preview_panel import PreviewPanel
from ui.validation_dialog import ValidationDialog


class MainWindow(ctk.CTk):
    def __init__(self, assets_dir: Path = None):
        super().__init__()
        self.title("🖨️ Генератор дипломов")
        self.geometry("950x750")
        self.minsize(800, 600)
        self.assets_dir = assets_dir or Path(__file__).parent.parent / "assets" / "templates"
        # === КРИТИЧЕСКИ ВАЖНО: создаём status_var ДО всех остальных операций ===
        self.status_var = ctk.StringVar(value="Инициализация...")

        # Инициализация сервисов
        self.pdf_generator = PDFGenerator()
        self.current_template = DiplomaTemplate.get_preset("gold")
        self.participants = []
        self.sample_participant = Participant(
            name="Иван Петров",
            position="1 место",
            nomination="Номинация «Лучший проект»",
            competition_name="Всероссийский конкурс",
            date="15 мая 2024"
        )

        # Для отмены генерации
        self.cancel_requested = False

        self._create_widgets()
        self.preview_panel.update_preview(self.current_template, self.sample_participant)
        self.status_var.set("✅ Готово! Выберите шаблон или загрузите участников.")

    def _create_widgets(self):
        # Верхняя панель управления
        control_frame = ctk.CTkFrame(self)
        control_frame.pack(fill="x", padx=10, pady=8)

        # Левая группа кнопок
        left_frame = ctk.CTkFrame(control_frame, fg_color="transparent")
        left_frame.pack(side="left", padx=5)

        ctk.CTkButton(
            left_frame,
            text="🖼️ Выбрать фон",
            command=self.select_background,
            width=140
        ).pack(side="left", padx=3)

        ctk.CTkButton(
            left_frame,
            text="✏️ Редактор шаблона",
            command=self.open_template_editor,
            fg_color="#4a6fa5",
            width=160
        ).pack(side="left", padx=3)

        ctk.CTkButton(
            left_frame,
            text="📥 Загрузить участников",
            command=self.load_participants,
            width=180
        ).pack(side="left", padx=3)

        # Правая группа кнопок
        right_frame = ctk.CTkFrame(control_frame, fg_color="transparent")
        right_frame.pack(side="right", padx=5)

        ctk.CTkButton(
            right_frame,
            text="💾 Сохранить шаблон",
            command=self.save_template,
            width=140,
            fg_color="gray"
        ).pack(side="left", padx=3)

        ctk.CTkButton(
            right_frame,
            text="📂 Загрузить шаблон",
            command=self.load_template,
            width=140,
            fg_color="gray"
        ).pack(side="left", padx=3)

        ctk.CTkButton(
            right_frame,
            text="🖨️ Сгенерировать PDF",
            command=self.generate_diplomas,
            fg_color="green",
            width=160
        ).pack(side="left", padx=3)

        # Статусная строка — ИСПОЛЬЗУЕМ УЖЕ СУЩЕСТВУЮЩИЙ self.status_var
        status_label = ctk.CTkLabel(
            self,
            textvariable=self.status_var,
            anchor="w",
            text_color="#555",
            font=("Arial", 12)
        )
        status_label.pack(fill="x", padx=15, pady=(0, 8))

        # Информационная панель
        info_frame = ctk.CTkFrame(self, fg_color="#e3f2fd", corner_radius=8)
        info_frame.pack(fill="x", padx=15, pady=(0, 10))

        info_text = (
            "✨ Советы:\n"
            "• Нажмите «🎨 Быстрый старт» ниже чтобы выбрать готовый шаблон с автоматическим фоном\n"
            "• «🖼️ Выбрать фон» — заменить фон вручную (если нужно)\n"
            "• Загрузите участников из CSV/Excel с колонками: ФИО, Место, Номинация, Конкурс, Дата"
        )
        ctk.CTkLabel(
            info_frame,
            text=info_text,
            justify="left",
            font=("Arial", 12),
            text_color="#1565c0"
        ).pack(padx=15, pady=10)

        # Панель выбора шаблонов
        self._create_template_selector()

        # Панель предпросмотра
        self.preview_panel = PreviewPanel(self)
        self.preview_panel.pack(fill="both", expand=True, padx=15, pady=(0, 15))

    def _create_template_selector(self):
        """Создать панель выбора готовых шаблонов"""
        # Панель выбора шаблонов
        template_frame = ctk.CTkFrame(self, fg_color="#e8f4fd", corner_radius=10)
        template_frame.pack(fill="x", padx=15, pady=(0, 10))

        ctk.CTkLabel(
            template_frame,
            text="🎨 Быстрый старт: выберите готовый шаблон",
            font=("Arial", 14, "bold"),
            text_color="#1565c0"
        ).pack(pady=(12, 8))

        # Кнопки шаблонов в одну строку
        buttons_frame = ctk.CTkFrame(template_frame, fg_color="transparent")
        buttons_frame.pack(fill="x", padx=20, pady=(0, 12))

        presets = DiplomaTemplate.get_preset_names()

        for label, preset_name in presets:
            btn = ctk.CTkButton(
                buttons_frame,
                text=label,
                command=lambda p=preset_name: self._apply_preset(p),
                width=200,
                height=45,
                font=("Arial", 12),
                fg_color="#bbdefb",
                hover_color="#90caf9",
                text_color="#0d47a1"
            )
            btn.pack(side="left", padx=8, expand=True, fill="x")

        # Подсказка
        hint = ctk.CTkLabel(
            template_frame,
            text="💡 Фон подставится автоматически из папки templates/",
            font=("Arial", 11),
            text_color="#546e7a",
            justify="left"
        )
        hint.pack(padx=20, pady=(0, 10))

    # ==================== МЕТОДЫ РАБОТЫ С ФОНОМ ====================
    def select_background(self):
        """Выбор фонового изображения"""
        path = filedialog.askopenfilename(
            title="Выберите фоновое изображение",
            filetypes=[
                ("Изображения", "*.jpg *.jpeg *.png *.bmp"),
                ("Все файлы", "*.*")
            ]
        )
        if path:
            # Обновляем фон в текущем шаблоне
            self.current_template.background_path = path
            # Обновляем предпросмотр
            preview_participant = self.participants[0] if self.participants else self.sample_participant
            self.preview_panel.update_preview(self.current_template, preview_participant)
            self.status_var.set(f"Фон выбран: {Path(path).name}")
            messagebox.showinfo("Фон добавлен", f"Фоновое изображение успешно добавлено:\n{Path(path).name}")

    # ==================== МЕТОДЫ РАБОТЫ С УЧАСТНИКАМИ ====================
    def load_participants(self):
        """Загрузка списка участников из CSV/Excel"""
        path = filedialog.askopenfilename(
            title="Выберите файл со списком участников",
            filetypes=[
                ("CSV файлы", "*.csv"),
                ("Excel файлы", "*.xlsx *.xls"),
                ("Все файлы", "*.*")
            ]
        )
        if not path:
            return

        try:
            path_obj = Path(path)
            if path.endswith(".csv"):
                self.participants = DataLoader.load_from_csv(path_obj)
            else:
                self.participants = DataLoader.load_from_excel(path_obj)

            count = len(self.participants)
            self.status_var.set(f"Загружено участников: {count}")
            messagebox.showinfo("Успех", f"Загружено {count} участников")

            # Обновляем предпросмотр первым участником
            if self.participants:
                self.preview_panel.update_preview(self.current_template, self.participants[0])
        except Exception as e:
            self.status_var.set(f"Ошибка загрузки: {str(e)[:80]}")
            messagebox.showerror("Ошибка", f"Не удалось загрузить участников:\n{e}")

    # ==================== МЕТОДЫ ГЕНЕРАЦИИ PDF ====================
    def generate_diplomas(self):
        """Генерация PDF дипломов с предварительной валидацией"""
        if not self.participants:
            messagebox.showwarning("Внимание", "Сначала загрузите список участников")
            return

        output_dir = filedialog.askdirectory(title="Выберите папку для сохранения дипломов")
        if not output_dir:
            return

        output_path = Path(output_dir)

        # === ЭТАП 1: Валидация всех данных ===
        self.status_var.set("🔍 Проверка данных перед генерацией...")
        self.update_idletasks()  # Обновить интерфейс немедленно

        report = ValidationService.validate_all(
            participants=self.participants,
            template=self.current_template,
            output_dir=output_path
        )

        # Показываем отчёт в модальном окне
        dialog = ValidationDialog(self, report)
        if not dialog.get_result():
            self.status_var.set("❌ Генерация отменена пользователем")
            return

        if report.has_errors:
            self.status_var.set("❌ Обнаружены критические ошибки — генерация невозможна")
            return

        # === ЭТАП 2: Показ прогресс-бара ===
        self._show_progress_dialog(len(self.participants))

        # Сброс флага отмены
        self.cancel_requested = False

        # Генерация в отдельном потоке
        def _generate():
            try:
                # Передаём коллбэк для обновления прогресса
                files = self._generate_with_progress(
                    participants=self.participants,
                    template=self.current_template,
                    output_dir=output_path,
                    total=len(self.participants)
                )

                if self.cancel_requested:
                    self.after(0, lambda: self._generation_cancelled(len(files), output_dir))
                else:
                    self.after(0, lambda: self._generation_complete(len(files), output_dir))

            except Exception as e:
                self.after(0, lambda: self._generation_error(e))
            finally:
                self.after(0, self._hide_progress_dialog)

        threading.Thread(target=_generate, daemon=True).start()

    def _generate_with_progress(self, participants, template, output_dir, total):
        """Генерация с периодическим обновлением прогресса"""
        generated_files = []

        for i, participant in enumerate(participants, 1):
            # Проверка отмены
            if self.cancel_requested:
                break

            try:
                safe_name = self.pdf_generator._sanitize_filename(participant.name or f"participant_{i}")
                filename = f"diploma_{i:03d}_{safe_name}.pdf"
                output_path = output_dir / filename

                self.pdf_generator.generate_single(participant, template, output_path)
                generated_files.append(output_path)

            except Exception as e:
                print(f"[ERROR] Диплом #{i} ({participant.name}): {e}")

            # Обновление прогресса каждые 5 дипломов или на последнем
            if i % 5 == 0 or i == total:
                current = min(i, total)
                self.after(0, lambda c=current, t=total: self._update_progress(c, t))

            # Короткая пауза для возможности отмены
            time.sleep(0.01)

        return generated_files

    def _show_progress_dialog(self, total: int):
        """Показать модальное окно прогресса"""
        self.progress_dialog = ctk.CTkToplevel(self)
        self.progress_dialog.title("Генерация дипломов")
        self.progress_dialog.geometry("400x180")
        self.progress_dialog.resizable(False, False)
        self.progress_dialog.transient(self)
        self.progress_dialog.grab_set()

        # Центрирование
        self.progress_dialog.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() // 2) - (self.progress_dialog.winfo_width() // 2)
        y = self.winfo_y() + (self.winfo_height() // 2) - (self.progress_dialog.winfo_height() // 2)
        self.progress_dialog.geometry(f"+{x}+{y}")

        # Элементы интерфейса
        ctk.CTkLabel(
            self.progress_dialog,
            text="Генерация дипломов...",
            font=("Arial", 14, "bold")
        ).pack(pady=(20, 10))

        self.progress_var = ctk.DoubleVar(value=0.0)
        self.progress_bar = ctk.CTkProgressBar(
            self.progress_dialog,
            variable=self.progress_var,
            width=300
        )
        self.progress_bar.pack(pady=10)
        self.progress_bar.set(0.0)

        self.progress_label = ctk.CTkLabel(
            self.progress_dialog,
            text=f"0 / {total}",
            font=("Arial", 12)
        )
        self.progress_label.pack(pady=5)

        self.cancel_button = ctk.CTkButton(
            self.progress_dialog,
            text="Отмена",
            command=self._request_cancel,
            fg_color="gray"
        )
        self.cancel_button.pack(pady=10)

    def _hide_progress_dialog(self):
        """Скрыть окно прогресса"""
        if hasattr(self, 'progress_dialog') and self.progress_dialog and self.progress_dialog.winfo_exists():
            self.progress_dialog.destroy()
            self.progress_dialog = None

    def _update_progress(self, current: int, total: int):
        """Обновить прогресс из основного потока"""
        if hasattr(self, 'progress_var') and self.progress_var:
            self.progress_var.set(current / total)
            self.progress_label.configure(text=f"{current} / {total}")
            self.status_var.set(f"Генерация: {current} из {total} дипломов")

    def _request_cancel(self):
        """Запрос на отмену генерации"""
        if messagebox.askyesno("Отмена генерации", "Остановить генерацию дипломов? Уже созданные файлы сохранятся."):
            self.cancel_requested = True
            self.cancel_button.configure(state="disabled", text="Отмена...")
            self.status_var.set("⏳ Остановка генерации...")

    def _generation_complete(self, count: int, output_dir: str):
        self.status_var.set(f"✅ Готово! Сгенерировано {count} дипломов")
        messagebox.showinfo(
            "Успех",
            f"Сгенерировано {count} дипломов.\nСохранено в папку:\n{output_dir}"
        )

    def _generation_cancelled(self, count: int, output_dir: str):
        self.status_var.set(f"⚠️ Генерация отменена. Создано {count} дипломов")
        messagebox.showinfo(
            "Отменено",
            f"Генерация остановлена пользователем.\nСоздано {count} дипломов в папке:\n{output_dir}"
        )

    def _generation_error(self, error: Exception):
        error_msg = str(error)[:150]  # Обрезаем длинные ошибки
        self.status_var.set(f"❌ Ошибка: {error_msg}")
        messagebox.showerror("Ошибка генерации", f"Не удалось сгенерировать дипломы:\n{error_msg}")

    # ==================== МЕТОДЫ РАБОТЫ С ШАБЛОНАМИ ====================
    def save_template(self):
        """Сохранить текущий шаблон в JSON"""
        path = filedialog.asksaveasfilename(
            title="Сохранить шаблон",
            defaultextension=".json",
            filetypes=[("JSON шаблоны", "*.json")],
            initialfile="diploma_template.json"
        )
        if path:
            try:
                self.current_template.save(Path(path))
                self.status_var.set(f"Шаблон сохранён: {Path(path).name}")
                messagebox.showinfo("Сохранено", "Шаблон успешно сохранён")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось сохранить шаблон:\n{e}")

    def load_template(self):
        """Загрузить шаблон из JSON"""
        path = filedialog.askopenfilename(
            title="Загрузить шаблон",
            filetypes=[("JSON шаблоны", "*.json")]
        )
        if path:
            try:
                self.current_template = DiplomaTemplate.load(Path(path))
                preview_participant = self.participants[0] if self.participants else self.sample_participant
                self.preview_panel.update_preview(self.current_template, preview_participant)
                self.status_var.set(f"Шаблон загружен: {self.current_template.name}")
                messagebox.showinfo("Загружено", f"Шаблон «{self.current_template.name}» загружен")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось загрузить шаблон:\n{e}")

    # ==================== МЕТОД РЕДАКТОРА ====================
    def open_template_editor(self):
        """Открыть визуальный редактор шаблона"""
        # Импорт внутри метода чтобы избежать циклических зависимостей
        from ui.template_editor import TemplateEditor

        def on_save(new_template):
            self.current_template = new_template
            # Обновляем предпросмотр
            preview_participant = self.participants[0] if self.participants else self.sample_participant
            self.preview_panel.update_preview(self.current_template, preview_participant)
            self.status_var.set(f"Шаблон обновлён: {len(self.current_template.fields)} полей")
            messagebox.showinfo("Сохранено", "Шаблон успешно обновлён в основном окне!")

        # Создаём модальное окно редактора
        editor = TemplateEditor(self, self.current_template, on_save)
        editor.grab_set()  # Блокируем основное окно пока открыт редактор

    def _apply_preset(self, preset_name: str):
        """Применить готовый шаблон с автоматической подстановкой фона"""
        # Сохраняем текущих участников для обновления предпросмотра
        preview_participant = self.participants[0] if self.participants else self.sample_participant

        # Загружаем пресет (фон подставится автоматически внутри get_preset)
        self.current_template = DiplomaTemplate.get_preset(preset_name)

        # Обновляем предпросмотр
        self.preview_panel.update_preview(self.current_template, preview_participant)

        # Формируем сообщение о результате
        bg_status = " с фоном" if self.current_template.background_path else " (без фона)"

        self.status_var.set(f"✅ Применён шаблон: {self.current_template.name}{bg_status}")

        # Если фон не найден — подсказка с ПРАВИЛЬНЫМИ именами файлов
        if not self.current_template.background_path:
            bg_filename = {
                "gold": "gold_preview.jpg",
                "modern": "modern_preview.jpg",
                "school": "school_preview.jpg"
            }.get(preset_name, "ваш_фон.jpg")

            messagebox.showinfo(
                "Фон не найден",
                f"Шаблон «{self.current_template.name}» применён.\n\n"
                f"Фон не загружен — файл не найден:\n"
                f"templates/{bg_filename}\n\n"
                f"💡 Совет: скопируйте вашу картинку в папку 'templates' с именем:\n"
                f"• {bg_filename}\n"
                f"Или выберите фон вручную кнопкой «🖼️ Выбрать фон»"
            )
        else:
            # Успешная загрузка фона — показываем краткую инфу
            bg_name = Path(self.current_template.background_path).name
            messagebox.showinfo(
                "Шаблон применён",
                f"✅ Выбран шаблон: {self.current_template.name}\n"
                f"🖼️ Фон: {bg_name}\n\n"
                f"Теперь загрузите список участников и нажмите «🖨️ Сгенерировать PDF»"
            )