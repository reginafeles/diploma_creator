import customtkinter as ctk
from tkinter import colorchooser
from models.template import DiplomaTemplate, TemplateField
from ui.preview_panel import PreviewPanel
from pathlib import Path


class TemplateEditor(ctk.CTkToplevel):
    """Визуальный редактор шаблона диплома"""

    FONTS = ["Helvetica", "Helvetica-Bold", "Helvetica-Oblique", "Courier", "Times-Roman"]
    COLORS = {
        "Чёрный": (0.0, 0.0, 0.0),
        "Тёмно-серый": (0.3, 0.3, 0.3),
        "Серый": (0.5, 0.5, 0.5),
        "Синий": (0.0, 0.0, 1.0),
        "Красный": (1.0, 0.0, 0.0),
        "Зелёный": (0.0, 0.5, 0.0)
    }

    def __init__(self, parent, template: DiplomaTemplate, on_save_callback):
        super().__init__(parent)
        self.title("🎨 Редактор шаблона диплома")
        self.geometry("1100x750")
        self.template = template
        self.on_save_callback = on_save_callback
        self.selected_field_index = None
        self.dragging_field = None

        # Для масштабирования координат между реальным дипломом и предпросмотром
        self.scale_x = 420 / template.width
        self.scale_y = 595 / template.height

        self._create_widgets()
        self._load_template_to_ui()

        # Центрирование окна относительно родителя
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() // 2) - (self.winfo_width() // 2)
        y = parent.winfo_y() + (parent.winfo_height() // 2) - (self.winfo_height() // 2)
        self.geometry(f"+{x}+{y}")

    def _create_widgets(self):
        # Основной фрейм с двумя колонками
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=15, pady=15)

        # Левая панель: управление полями
        left_panel = ctk.CTkFrame(main_frame, width=300)
        left_panel.pack(side="left", fill="y", padx=(0, 15))
        left_panel.pack_propagate(False)

        # Заголовок
        ctk.CTkLabel(left_panel, text="Поля диплома", font=("Arial", 16, "bold")).pack(pady=(10, 15))

        # Список полей
        list_frame = ctk.CTkFrame(left_panel)
        list_frame.pack(fill="both", expand=True, padx=5)

        self.fields_listbox = ctk.CTkTextbox(list_frame, height=150, wrap="none")
        self.fields_listbox.pack(fill="both", expand=True, pady=(0, 10))
        self.fields_listbox.configure(state="disabled")
        self.fields_listbox.bind("<ButtonRelease-1>", self._on_field_select)

        # Кнопки управления полями
        btn_frame = ctk.CTkFrame(left_panel)
        btn_frame.pack(fill="x", pady=(0, 15))

        ctk.CTkButton(btn_frame, text="➕ Добавить поле", command=self._add_field_dialog).pack(pady=3, fill="x")
        ctk.CTkButton(btn_frame, text="🗑️ Удалить поле", command=self._delete_field).pack(pady=3, fill="x")
        ctk.CTkButton(btn_frame, text="↑ Вверх", command=lambda: self._move_field(-1)).pack(pady=3, fill="x")
        ctk.CTkButton(btn_frame, text="↓ Вниз", command=lambda: self._move_field(1)).pack(pady=3, fill="x")

        # Панель свойств выбранного поля
        props_frame = ctk.CTkFrame(left_panel)
        props_frame.pack(fill="x", pady=(0, 15))

        ctk.CTkLabel(props_frame, text="Свойства поля", font=("Arial", 14, "bold")).pack(pady=(10, 8))

        # Название поля
        name_frame = ctk.CTkFrame(props_frame)
        name_frame.pack(fill="x", padx=10, pady=3)
        ctk.CTkLabel(name_frame, text="Имя поля:").pack(side="left")
        self.field_name_var = ctk.StringVar()
        ctk.CTkEntry(name_frame, textvariable=self.field_name_var, state="readonly").pack(side="right", fill="x",
                                                                                          expand=True, padx=(10, 0))

        # Шрифт
        font_frame = ctk.CTkFrame(props_frame)
        font_frame.pack(fill="x", padx=10, pady=3)
        ctk.CTkLabel(font_frame, text="Шрифт:").pack(side="left")
        self.font_var = ctk.StringVar(value="Helvetica-Bold")
        ctk.CTkOptionMenu(font_frame, variable=self.font_var, values=self.FONTS,
                          command=self._update_field_property).pack(side="right", fill="x", expand=True, padx=(10, 0))

        # Размер шрифта
        size_frame = ctk.CTkFrame(props_frame)
        size_frame.pack(fill="x", padx=10, pady=3)
        ctk.CTkLabel(size_frame, text="Размер:").pack(side="left")
        self.size_var = ctk.IntVar(value=24)
        ctk.CTkSlider(size_frame, from_=8, to=72, variable=self.size_var,
                      command=lambda _: self._update_field_property()).pack(side="right", fill="x", expand=True,
                                                                            padx=(10, 0))
        self.size_label = ctk.CTkLabel(size_frame, text="24")
        self.size_label.pack(side="right", padx=(5, 0))
        self.size_var.trace_add("write", lambda *args: self.size_label.configure(text=str(self.size_var.get())))

        # Цвет
        color_frame = ctk.CTkFrame(props_frame)
        color_frame.pack(fill="x", padx=10, pady=3)
        ctk.CTkLabel(color_frame, text="Цвет:").pack(side="left")
        self.color_var = ctk.StringVar(value="Чёрный")
        ctk.CTkOptionMenu(color_frame, variable=self.color_var, values=list(self.COLORS.keys()),
                          command=self._update_field_property).pack(side="right", fill="x", expand=True, padx=(10, 0))

        # Тестовый текст для предпросмотра
        preview_text_frame = ctk.CTkFrame(props_frame)
        preview_text_frame.pack(fill="x", padx=10, pady=(15, 10))
        ctk.CTkLabel(preview_text_frame, text="Тестовый текст:").pack(anchor="w")
        self.preview_text_var = ctk.StringVar(value="Иван Петров")
        ctk.CTkEntry(preview_text_frame, textvariable=self.preview_text_var).pack(fill="x", pady=(5, 0))
        self.preview_text_var.trace_add("write", lambda *args: self.preview_panel.update_preview(self.template,
                                                                                                 preview_text=self.preview_text_var.get(),
                                                                                                 selected_field=self.selected_field_index))

        # Правая панель: визуальный редактор
        right_panel = ctk.CTkFrame(main_frame)
        right_panel.pack(side="right", fill="both", expand=True)

        # Заголовок редактора
        ctk.CTkLabel(right_panel, text="Визуальный редактор (перетаскивайте поля мышью)",
                     font=("Arial", 16, "bold"), text_color="#1e88e5").pack(pady=(10, 5))

        # Панель предпросмотра с поддержкой drag-and-drop
        self.preview_panel = EditablePreviewPanel(
            right_panel,
            width=420,
            height=595,
            on_field_drag=self._on_field_drag,
            on_field_click=self._on_preview_field_click
        )
        self.preview_panel.pack(fill="both", expand=True, padx=10, pady=10)

        # Нижняя панель: кнопки действия
        bottom_frame = ctk.CTkFrame(self)
        bottom_frame.pack(fill="x", padx=15, pady=(0, 15))

        ctk.CTkButton(bottom_frame, text="💾 Сохранить шаблон",
                      command=self._save_template, fg_color="green", width=150).pack(side="right", padx=5)
        ctk.CTkButton(bottom_frame, text="↺ Сбросить",
                      command=self._reset_template, fg_color="gray", width=120).pack(side="right", padx=5)
        ctk.CTkButton(bottom_frame, text="❌ Отмена",
                      command=self.destroy, width=100).pack(side="left", padx=5)

    def _load_template_to_ui(self):
        """Загрузить шаблон в интерфейс"""
        self._update_fields_list()
        self.preview_panel.update_preview(self.template)

    def _update_fields_list(self):
        """Обновить список полей в UI"""
        self.fields_listbox.configure(state="normal")
        self.fields_listbox.delete("1.0", "end")

        if not self.template.fields:
            self.fields_listbox.insert("end", "Нет полей\n")
        else:
            for i, field in enumerate(self.template.fields):
                marker = "▶ " if i == self.selected_field_index else "  "
                self.fields_listbox.insert("end", f"{marker}{i + 1}. {field.name} ({field.font_size}pt)\n")

        self.fields_listbox.configure(state="disabled")
        self._update_property_panel()

    def _update_property_panel(self):
        """Обновить панель свойств для выбранного поля"""
        if self.selected_field_index is None or not self.template.fields:
            self.field_name_var.set("")
            self.font_var.set("Helvetica-Bold")
            self.size_var.set(24)
            self.color_var.set("Чёрный")
            return

        field = self.template.fields[self.selected_field_index]
        self.field_name_var.set(field.name)
        self.font_var.set(field.font_name)
        self.size_var.set(field.font_size)
        # Найти имя цвета по значению
        color_name = "Чёрный"
        for name, rgb in self.COLORS.items():
            if rgb == field.color:
                color_name = name
                break
        self.color_var.set(color_name)

    def _on_field_select(self, event):
        """Выбор поля из списка"""
        # Определяем индекс по позиции клика
        y = event.y
        line_height = 20  # приблизительная высота строки
        index = y // line_height

        if 0 <= index < len(self.template.fields):
            self.selected_field_index = index
            self._update_fields_list()
            self.preview_panel.update_preview(self.template, selected_field=index)

    def _on_preview_field_click(self, field_index):
        """Выбор поля кликом по предпросмотру"""
        self.selected_field_index = field_index
        self._update_fields_list()

    def _on_field_drag(self, field_index, x_preview, y_preview):
        """Обработка перетаскивания поля (координаты в пикселях предпросмотра)"""
        if field_index is None or field_index >= len(self.template.fields):
            return

        # Конвертируем координаты предпросмотра → реальные координаты диплома
        x_real = x_preview / self.scale_x
        y_real = y_preview / self.scale_y

        self.template.fields[field_index].x = x_real
        self.template.fields[field_index].y = y_real

        # Обновляем предпросмотр
        self.preview_panel.update_preview(self.template, selected_field=self.selected_field_index)

    def _update_field_property(self, *args):
        """Обновить свойства выбранного поля"""
        if self.selected_field_index is None or not self.template.fields:
            return

        field = self.template.fields[self.selected_field_index]
        field.font_name = self.font_var.get()
        field.font_size = self.size_var.get()
        field.color = self.COLORS.get(self.color_var.get(), (0.0, 0.0, 0.0))

        self.preview_panel.update_preview(self.template, selected_field=self.selected_field_index)

    def _add_field_dialog(self):
        """Диалог добавления нового поля"""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Добавить поле")
        dialog.geometry("350x200")
        dialog.transient(self)
        dialog.grab_set()

        # Центрирование
        dialog.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() // 2) - (dialog.winfo_width() // 2)
        y = self.winfo_y() + (self.winfo_height() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")

        ctk.CTkLabel(dialog, text="Имя поля (латиницей):", font=("Arial", 12)).pack(pady=(20, 5))
        field_name = ctk.StringVar(value=f"field_{len(self.template.fields) + 1}")
        entry = ctk.CTkEntry(dialog, textvariable=field_name, width=250)
        entry.pack(pady=5)
        entry.focus()

        def add():
            name = field_name.get().strip()
            if not name:
                return

            # Добавляем поле в центр диплома
            new_field = TemplateField(
                name=name,
                x=self.template.width / 2 - 50,
                y=self.template.height / 2,
                font_size=24,
                font_name="Helvetica-Bold",
                color=(0.0, 0.0, 0.0)
            )
            self.template.fields.append(new_field)
            self.selected_field_index = len(self.template.fields) - 1
            self._update_fields_list()
            self.preview_panel.update_preview(self.template, selected_field=self.selected_field_index)
            dialog.destroy()

        btn_frame = ctk.CTkFrame(dialog)
        btn_frame.pack(pady=15)
        ctk.CTkButton(btn_frame, text="Добавить", command=add, width=100).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="Отмена", command=dialog.destroy, width=100).pack(side="left", padx=5)

        entry.bind("<Return>", lambda e: add())

    def _delete_field(self):
        """Удалить выбранное поле"""
        if self.selected_field_index is None or not self.template.fields:
            return

        if len(self.template.fields) == 1:
            ctk.CTkMessageBox.show_warning("Внимание", "Нельзя удалить последнее поле")
            return

        del self.template.fields[self.selected_field_index]
        if self.selected_field_index >= len(self.template.fields):
            self.selected_field_index = len(self.template.fields) - 1

        self._update_fields_list()
        self.preview_panel.update_preview(self.template, selected_field=self.selected_field_index)

    def _move_field(self, direction: int):
        """Переместить поле в списке (для изменения z-order)"""
        if self.selected_field_index is None or not self.template.fields:
            return

        new_index = self.selected_field_index + direction
        if new_index < 0 or new_index >= len(self.template.fields):
            return

        # Меняем местами в списке
        self.template.fields[self.selected_field_index], self.template.fields[new_index] = \
            self.template.fields[new_index], self.template.fields[self.selected_field_index]

        self.selected_field_index = new_index
        self._update_fields_list()
        self.preview_panel.update_preview(self.template, selected_field=self.selected_field_index)

    def _reset_template(self):
        """Сбросить шаблон к базовому"""
        from models.template import DiplomaTemplate
        self.template = DiplomaTemplate.create_default()
        self.selected_field_index = 0
        self._load_template_to_ui()

    def _save_template(self):
        """Сохранить шаблон и закрыть редактор"""
        # Сохраняем фон из оригинального шаблона (чтобы не потерять)
        # Вызываем коллбэк в родительском окне
        self.on_save_callback(self.template)
        self.destroy()


class EditablePreviewPanel(ctk.CTkCanvas):
    """Панель предпросмотра с поддержкой перетаскивания полей"""

    def __init__(self, master, width, height, on_field_drag, on_field_click):
        super().__init__(
            master,
            width=width,
            height=height,
            bg="white",
            highlightthickness=1,
            highlightbackground="#aaa"
        )
        self.width = width
        self.height = height
        self.on_field_drag = on_field_drag
        self.on_field_click = on_field_click
        self.selected_field_index = None
        self.drag_start = None
        self.drag_field_index = None

        # Привязка событий мыши
        self.bind("<Button-1>", self._on_mouse_down)
        self.bind("<B1-Motion>", self._on_mouse_drag)
        self.bind("<ButtonRelease-1>", self._on_mouse_up)

        self._draw_empty_state()

    def _draw_empty_state(self):
        self.delete("all")
        self.create_rectangle(20, 20, self.width - 20, self.height - 20, outline="#999", width=2, dash=(4, 2))
        self.create_text(
            self.width // 2, self.height // 2,
            text="Диплом без фона\n(перетащите поля для позиционирования)",
            fill="#888",
            font=("Helvetica", 14),
            justify="center"
        )

    def update_preview(self, template, preview_text="Иван Петров", selected_field=None):
        """Обновить предпросмотр с возможностью редактирования"""
        self.delete("all")
        self.selected_field_index = selected_field

        # Фон (если есть)
        has_background = template.background_path and Path(template.background_path).exists()
        if not has_background:
            self.create_rectangle(20, 20, self.width - 20, self.height - 20, outline="#666", width=2, fill="#f9f9f9")

        # Масштабирование
        scale_x = self.width / template.width
        scale_y = self.height / template.height

        # Рисуем поля
        for idx, field in enumerate(template.fields):
            x_preview = field.x * scale_x
            y_preview = field.y * scale_y

            # Текст для отображения
            display_text = preview_text if field.name.lower() in ("name", "фио", "участник") else field.name.upper()

            # Выбираем начертание шрифта для предпросмотра
            weight = "bold" if "Bold" in field.font_name else "normal"
            size_preview = max(8, int(field.font_size * 0.6))

            # Цвет рамки (выделение выбранного поля)
            outline_color = "#1e88e5" if idx == selected_field else "#aaa"
            fill_color = "white" if idx == selected_field else ""

            # Рисуем "хитбокс" для перетаскивания
            text_width = len(display_text) * (size_preview * 0.6)
            text_height = size_preview * 1.2

            self.create_rectangle(
                x_preview - 5, y_preview - text_height + 5,
                x_preview + text_width + 5, y_preview + 5,
                outline=outline_color,
                fill=fill_color,
                width=2 if idx == selected_field else 1,
                tags=f"field_{idx}"
            )

            # Текст
            self.create_text(
                x_preview, y_preview,
                text=display_text,
                anchor="sw",
                font=("Helvetica", size_preview, weight),
                fill="#000",
                tags=f"field_{idx}"
            )

            # Метка индекса поля (для удобства)
            self.create_oval(
                x_preview - 12, y_preview - text_height - 8,
                x_preview - 4, y_preview - text_height,
                fill=outline_color,
                outline="",
                tags=f"field_{idx}"
            )
            self.create_text(
                x_preview - 8, y_preview - text_height - 4,
                text=str(idx + 1),
                fill="white",
                font=("Arial", 7, "bold"),
                tags=f"field_{idx}"
            )

    def _on_mouse_down(self, event):
        """Начало перетаскивания поля"""
        # Определяем, кликнули ли мы на поле
        items = self.find_closest(event.x, event.y)
        if not items:
            return

        tags = self.gettags(items[0])
        for tag in tags:
            if tag.startswith("field_"):
                field_index = int(tag.split("_")[1])
                self.drag_field_index = field_index
                self.drag_start = (event.x, event.y)
                self.on_field_click(field_index)
                break

    def _on_mouse_drag(self, event):
        """Перетаскивание поля"""
        if self.drag_field_index is None or self.drag_start is None:
            return

        # Обновляем координаты поля в реальном времени
        self.on_field_drag(self.drag_field_index, event.x, event.y)

    def _on_mouse_up(self, event):
        """Завершение перетаскивания"""
        self.drag_field_index = None
        self.drag_start = None