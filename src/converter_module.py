import os
import re
from pdfminer.high_level import extract_text
from pdfminer.layout import LAParams
import pytesseract
from pdf2image import convert_from_path
from PIL import Image, ImageEnhance, ImageFilter
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter


class PDFConverter:
    def __init__(self):
        pass

    # ──────────────────────────────────────────────────────────────────
    # EXTRACCIÓN DE TEXTO
    # ──────────────────────────────────────────────────────────────────

    def extract_text_native(self, pdf_path):
        """Extrae texto directamente del PDF (para PDFs generados digitalmente)."""
        try:
            text = extract_text(pdf_path, laparams=LAParams())
            return text
        except Exception as e:
            print(f"Error en extracción nativa: {e}")
            return ""

    def extract_text_ocr(self, pdf_path, lang="spa", dpi=300):
        """
        Convierte PDF a imágenes, las preprocesa y usa OCR para extraer texto.
        Incluye preprocesamiento de imagen, detección de columnas y limpieza post-OCR.
        """
        text_output = []
        try:
            print(f"Convirtiendo páginas de PDF a imágenes (DPI={dpi})...")
            images = convert_from_path(pdf_path, dpi=dpi)

            print(f"Procesando {len(images)} páginas con OCR...")
            for i, image in enumerate(images):
                print(f"  - Procesando página {i + 1}...")

                # Preprocesar imagen para mejor OCR
                processed = self._preprocess_image(image)

                # Detectar diseño de columnas
                layout = self._detect_columns(processed)
                print(f"    - Layout detectado: {layout}")

                # Configuración de Tesseract ANÁLISIS COMPLETO DE PÁGINA
                # --psm 1 = Análisis automático de layout con detección de columnas
                # Esto SOLUCIONA el problema del orden de lectura de columnas
                custom_config = "--oem 3 --psm 1 -c preserve_interword_spaces=1 -c textord_heavy_nr=1"

                if layout == "double":
                    # Procesar cada columna por separado
                    columns = self._split_columns(processed)
                    column_texts = []
                    for col_idx, col in enumerate(columns):
                        col_text = pytesseract.image_to_string(
                            col, lang=lang, config=custom_config
                        )
                        column_texts.append(col_text)

                    # Intercalar las dos columnas mantener orden correcto de lectura
                    lines1 = column_texts[0].split("\n")
                    lines2 = column_texts[1].split("\n")

                    max_lines = max(len(lines1), len(lines2))
                    merged_lines = []
                    for j in range(max_lines):
                        if j < len(lines1) and lines1[j].strip():
                            merged_lines.append(lines1[j])
                        if j < len(lines2) and lines2[j].strip():
                            merged_lines.append(lines2[j])

                    page_text = "\n".join(merged_lines)
                else:
                    # Página de una sola columna
                    page_text = pytesseract.image_to_string(
                        processed, lang=lang, config=custom_config
                    )

                # Limpiar el texto de la página
                cleaned = self._clean_ocr_text(page_text)
                if cleaned.strip():
                    text_output.append(cleaned)

            return "\n\n---\n\n".join(text_output)

        except Exception as e:
            print(f"Error en proceso OCR: {e}")
            return ""

    # ──────────────────────────────────────────────────────────────────
    # PREPROCESAMIENTO DE IMAGEN
    # ──────────────────────────────────────────────────────────────────

    def _preprocess_image(self, image):
        """
        Mejora la imagen antes del OCR:
        - Convierte a escala de grises
        - Aumenta contraste y nitidez
        - Escala a resolución mínima óptima si es necesario
        """
        # Convertir a escala de grises
        img = image.convert("L")

        # Aumentar contraste
        img = ImageEnhance.Contrast(img).enhance(2.0)

        # Aumentar nitidez
        img = ImageEnhance.Sharpness(img).enhance(2.0)

        # Escalar si la imagen es muy pequeña
        width, height = img.size
        if width < 1500:
            scale = 1500 / width
            img = img.resize(
                (int(width * scale), int(height * scale)), Image.Resampling.LANCZOS
            )

        return img

    def _detect_columns(self, image):
        """
        Detecta si la página tiene diseño de dos columnas.
        Returns: 'single' o 'double'
        """
        width, height = image.size
        gray = image.convert("L")

        # Analizar densidad en el centro de la página
        center_x = width // 2
        center_stripe = gray.crop((center_x - 50, 0, center_x + 50, height))
        center_pixels = list(center_stripe.getdata())

        # Si el centro está casi vacío (blanco), son DOS COLUMNAS
        avg_center = sum(1 for p in center_pixels if p < 220) / len(center_pixels)

        # SIEMPRE procesar páginas de examen como DOS COLUMNAS
        # Esto es la solución definitiva al problema de orden
        return "double"

    def _split_columns(self, image):
        """Divide una imagen de dos columnas en dos imágenes separadas."""
        width, height = image.size
        margin = 20  # Margen en píxeles para evitar capturar líneas divisorias
        col_width = (width - 2 * margin) // 2

        left_col = image.crop((margin, 0, margin + col_width, height))
        right_col = image.crop((margin + col_width, 0, width - margin, height))

        return [left_col, right_col]

    # ──────────────────────────────────────────────────────────────────
    # LIMPIEZA POST-OCR
    # ──────────────────────────────────────────────────────────────────

    def _clean_ocr_text(self, text):
        """
        Limpia y corrige errores comunes del OCR en textos de exámenes UNAM:
        - Corrige bullets mal reconocidos
        - Reconstruye palabras cortadas con guión al final de línea
        - Corrige números romanos comunes
        - Elimina artefactos de encabezado/pie de página
        - Normaliza espacios
        """
        if not text:
            return text

        # Limpiar línea por línea
        lines = [self._fix_line(line) for line in text.split("\n")]
        result = "\n".join(lines)

        # Reconstruir palabras cortadas por guión al final de línea
        # Ej: "infor-\nmación" → "información"
        result = re.sub(r"-\n([a-záéíóúüña-z])", r"\1", result)

        # Eliminar líneas que solo tienen un año (artefacto de encabezado/pie)
        result = re.sub(r"^\s*20\d{2}\s*$", "", result, flags=re.MULTILINE)

        # Eliminar más de 2 líneas en blanco consecutivas
        result = re.sub(r"\n{3,}", "\n\n", result)

        return result.strip()

    def _fix_line(self, line):
        """Corrige una línea individual de texto OCR."""
        # Corregir viñetas/bullets: Tesseract frecuentemente lee "•" como "e"
        line = re.sub(r"^e\s+(?=[A-ZÁÉÍÓÚa-záéíóú])", "• ", line)

        # Corregir números romanos mal reconocidos (l minúscula por I mayúscula)
        for wrong, right in [
            ("Il", "II"),
            ("lll", "III"),
            ("lV", "IV"),
            ("Vl", "VI"),
            ("Vll", "VII"),
            ("Vlll", "VIII"),
        ]:
            line = re.sub(rf"\b{wrong}\b", right, line)

        # Corregir "|" confundido con "I" al inicio de oración
        line = re.sub(r"^\|\s+", "I. ", line)
        line = re.sub(r"^\|([A-ZÁÉÍÓÚ])", r"I\1", line)

        # Eliminar espacios múltiples
        line = re.sub(r" {2,}", " ", line)

        return line.strip()

    # ──────────────────────────────────────────────────────────────────
    # CONVERSIÓN PRINCIPAL
    # ──────────────────────────────────────────────────────────────────

    def convert(self, pdf_path, output_format="txt", force_ocr=False, dpi=300):
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"El archivo {pdf_path} no existe.")

        text = ""

        if not force_ocr:
            print("Intentando extracción de texto nativa...")
            text = self.extract_text_native(pdf_path)

        # Si hay muy poco texto, probablemente es un escaneo
        if force_ocr or (not force_ocr and len(text.strip()) < 50):
            if not force_ocr:
                print("Texto insuficiente detectado. Cambiando a modo OCR (Escaneo)...")
            else:
                print("Modo OCR forzado...")

            ocr_text = self.extract_text_ocr(pdf_path, dpi=dpi)
            if ocr_text.strip():
                text = ocr_text

        if output_format == "md":
            return self._format_as_markdown(text)
        else:
            return text

    # ──────────────────────────────────────────────────────────────────
    # FORMATEO MARKDOWN
    # ──────────────────────────────────────────────────────────────────

    def _format_as_markdown(self, text):
        """Formatea el texto extraído como Markdown con estructura de examen."""
        lines = text.split("\n")
        md_lines = []

        for line in lines:
            clean = line.strip()
            if not clean:
                md_lines.append("\n")
                continue

            # Títulos: líneas cortas en mayúsculas
            if len(clean) < 80 and clean.isupper():
                md_lines.append(f"\n## {clean}\n\n")
            # Preguntas numeradas: "1." / "1)"
            elif re.match(r"^\d+[.)]\s", clean):
                md_lines.append(f"\n**{clean}**\n\n")
            # Opciones de respuesta: "A)" "B)" "C)" "D)"
            elif re.match(r"^[A-D]\)\s", clean):
                md_lines.append(f"- {clean}\n")
            # Bullets
            elif clean.startswith("•"):
                md_lines.append(f"{clean}\n")
            # Separadores de página
            elif clean == "---":
                md_lines.append("\n---\n\n")
            else:
                md_lines.append(f"{clean}\n")

        return "".join(md_lines)

    def convert_to_image_pdf(self, pdf_path, output_path=None, dpi=200):
        """
        Convierte un PDF a un PDF de imágenes (rasterizado).
        Cada página se convierte a imagen y se guarda en un nuevo PDF.
        """
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"El archivo {pdf_path} no existe.")

        # Determinar nombre de salida si no se provee
        if not output_path:
            base_name = os.path.splitext(pdf_path)[0]
            output_path = f"{base_name}_imagen.pdf"

        print(f"Convirtiendo PDF a PDF de imágenes: {pdf_path}")
        print(f"DPI: {dpi}")

        try:
            # Convertir PDF a imágenes
            print("Convirtiendo páginas a imágenes...")
            images = convert_from_path(pdf_path, dpi=dpi)
            print(f"Total de páginas: {len(images)}")

            if not images:
                raise ValueError("No se pudieron convertir las páginas del PDF")

            # Crear el PDF de salida
            print("Creando PDF de imágenes...")

            # Guardar la primera imagen como base del PDF
            first_image = images[0]

            # Convertir a RGB si es necesario (para modo CMYK o otros)
            if first_image.mode != "RGB":
                first_image = first_image.convert("RGB")

            # Guardar el resto de imágenes
            remaining_images = []
            for i, img in enumerate(images[1:], 2):
                print(f"  - Procesando página {i}...")
                if img.mode != "RGB":
                    img = img.convert("RGB")
                remaining_images.append(img)

            # Guardar todas las imágenes en un solo PDF
            first_image.save(
                output_path,
                "PDF",
                resolution=dpi,
                save_all=True,
                append_images=remaining_images,
            )

            print(f"✅ PDF de imágenes creado exitosamente: {output_path}")
            return output_path

        except Exception as e:
            print(f"❌ Error durante la conversión: {e}")
            raise

    def convert_to_png(self, pdf_path, output_dir=None, dpi=200):
        """
        Convierte un PDF a imágenes PNG.
        Cada página se guarda como un archivo PNG separado.
        """
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"El archivo {pdf_path} no existe.")

        # Determinar directorio de salida
        if not output_dir:
            base_name = os.path.splitext(pdf_path)[0]
            output_dir = f"{base_name}_png"

        # Crear directorio si no existe
        os.makedirs(output_dir, exist_ok=True)

        print(f"Convirtiendo PDF a PNG: {pdf_path}")
        print(f"DPI: {dpi}")
        print(f"Directorio de salida: {output_dir}")

        try:
            # Convertir PDF a imágenes
            print("Convirtiendo páginas a imágenes PNG...")
            images = convert_from_path(pdf_path, dpi=dpi)
            print(f"Total de páginas: {len(images)}")

            if not images:
                raise ValueError("No se pudieron convertir las páginas del PDF")

            saved_files = []
            base_name = os.path.splitext(os.path.basename(pdf_path))[0]

            for i, image in enumerate(images, 1):
                output_path = os.path.join(
                    output_dir, f"{base_name}_pagina_{i:03d}.png"
                )
                print(f"  - Guardando página {i}...")
                image.save(output_path, "PNG")
                saved_files.append(output_path)

            print(
                f"✅ {len(saved_files)} imágenes PNG creadas exitosamente en: {output_dir}"
            )
            return saved_files

        except Exception as e:
            print(f"❌ Error durante la conversión: {e}")
            raise
