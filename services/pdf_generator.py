from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from pathlib import Path
from PIL import Image

from models.participant import Participant
from models.template import DiplomaTemplate
import time


class PDFGenerator:
    """Сервис генерации PDF дипломов"""

    def __init__(self):
        self.cancel_flag = False

    def generate_batch(self, participants: list, template: DiplomaTemplate, output_dir: Path) -> list[Path]:
        """Массовая генерация дипломов с возможностью отмены"""
        output_dir.mkdir(parents=True, exist_ok=True)
        generated_files = []
        errors = []

        total = len(participants)
        start_time = time.time()

        for i, participant in enumerate(participants, 1):
            # Проверка запроса на отмену
            if hasattr(self, 'cancel_flag') and self.cancel_flag:
                self.cancel_flag = False
                raise Exception(f"Генерация отменена пользователем после {i - 1} дипломов")

            # Обновление прогресса (вызывается из основного потока через after)
            if hasattr(self, '_progress_callback'):
                self._progress_callback(i, total)

            try:
                safe_name = self._sanitize_filename(participant.name or f"participant_{i}")
                filename = f"diploma_{i:03d}_{safe_name}.pdf"
                output_path = output_dir / filename

                self.generate_single(participant, template, output_path)
                generated_files.append(output_path)

            except Exception as e:
                errors.append(f"Ошибка генерации диплома #{i} ({participant.name}): {str(e)[:100]}")
                print(f"[ERROR] Диплом #{i}: {e}")

            # Небольшая пауза чтобы не блокировать UI при очень быстрой генерации
            if i % 10 == 0:
                time.sleep(0.01)

        # Формирование отчёта об ошибках
        if errors:
            error_report = output_dir / "errors_log.txt"
            with open(error_report, "w", encoding="utf-8") as f:
                f.write(f"Отчёт об ошибках генерации ({time.strftime('%Y-%m-%d %H:%M:%S')})\n")
                f.write(f"Всего участников: {total}\n")
                f.write(f"Успешно сгенерировано: {len(generated_files)}\n")
                f.write(f"Ошибок: {len(errors)}\n\n")
                f.write("Список ошибок:\n")
                f.write("\n".join(errors))

            print(f"Отчёт об ошибках сохранён: {error_report}")

        elapsed = time.time() - start_time
        print(f"Генерация завершена за {elapsed:.1f} сек ({total} дипломов)")

        return generated_files

    def generate_single(self, participant: Participant, template: DiplomaTemplate, output_path: Path):
        """Генерация одного диплома с поддержкой выравнивания"""
        c = canvas.Canvas(str(output_path), pagesize=(template.width, template.height))

        # Фоновое изображение (если указано и существует)
        if template.background_path and Path(template.background_path).exists():
            self._draw_background(c, template.background_path, template.width, template.height)

        # Текстовые поля
        for field in template.fields:
            # Получаем значение поля с резервными вариантами
            value = participant.get_field(field.name, "")

            # Если поле специальное — формируем текст динамически
            if field.name == "header" and not value:
                value = "НАГРАЖДАЕТСЯ" if "gold" in template.name.lower() else "СЕРТИФИКАТ УЧАСТИЯ"
            elif field.name == "achievement" and not value:
                pos = participant.get_field("position", "участие")
                value = f"за {pos}" if "gold" in template.name.lower() else f"за {pos} место"
            elif field.name == "signature_left" and not value:
                value = "Директор"
            elif field.name == "signature_right" and not value:
                value = "_______________"
            elif field.name == "divider":
                # Рисуем линию вместо текста
                c.setLineWidth(1)
                c.setStrokeColorRGB(0.8, 0.8, 0.8)
                c.line(80, template.height - 360, 515, template.height - 360)
                continue

            # Защита от пустых значений
            if not value or value == "nan":
                value = f"[{field.name}]"

            # Исправление цвета: конвертация (0-255) → (0.0-1.0) если нужно
            if max(field.color) > 1:
                color = tuple(v / 255.0 for v in field.color)
            else:
                color = field.color

            c.setFont(field.font_name, field.font_size)
            c.setFillColorRGB(*color)

            # Выравнивание текста
            if field.alignment == "center":
                c.drawCentredString(field.x, template.height - field.y, value)
            elif field.alignment == "right":
                c.drawRightString(field.x, template.height - field.y, value)
            else:  # left
                c.drawString(field.x, template.height - field.y, value)

        c.save()

    def _draw_background(self, canvas_obj, image_path: str, width: float, height: float):
        """Отрисовка фонового изображения"""
        try:
            img = Image.open(image_path)
            if img.mode != "RGB":
                img = img.convert("RGB")

            img_width, img_height = img.size
            scale = min(width / img_width, height / img_height)
            new_width = img_width * scale
            new_height = img_height * scale
            x = (width - new_width) / 2
            y = (height - new_height) / 2

            canvas_obj.drawImage(
                ImageReader(img),
                x, y,
                width=new_width,
                height=new_height,
                preserveAspectRatio=True
            )
        except Exception as e:
            print(f"Ошибка загрузки фона: {e}")

    def generate_batch(self, participants: list[Participant], template: DiplomaTemplate, output_dir: Path) -> list[
        Path]:
        """Массовая генерация дипломов"""
        output_dir.mkdir(parents=True, exist_ok=True)
        generated_files = []

        for i, participant in enumerate(participants, 1):
            safe_name = self._sanitize_filename(participant.name or f"participant_{i}")
            filename = f"diploma_{i:03d}_{safe_name}.pdf"
            output_path = output_dir / filename
            self.generate_single(participant, template, output_path)
            generated_files.append(output_path)

        return generated_files

    @staticmethod
    def _sanitize_filename(name: str) -> str:
        """Очистка имени файла от недопустимых символов"""
        return "".join(c if c.isalnum() or c in (" ", "_", "-") else "_" for c in name).strip().replace(" ", "_")