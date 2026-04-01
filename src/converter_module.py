import os
from io import StringIO
from pdfminer.high_level import extract_text
from pdfminer.layout import LAParams
import pytesseract
from pdf2image import convert_from_path
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter


class PDFConverter:
    def __init__(self):
        pass

    def extract_text_native(self, pdf_path):
        """Intenta extraer texto directamente del PDF (para PDFs generados digitalmente)."""
        try:
            text = extract_text(pdf_path, laparams=LAParams())
            return text
        except Exception as e:
            print(f"Error en extracción nativa: {e}")
            return ""

    def extract_text_ocr(self, pdf_path, lang="spa"):
        """Convierte PDF a imágenes y usa OCR para extraer texto (para escaneos)."""
        text_output = []
        try:
            print("Convirtiendo páginas de PDF a imágenes para OCR...")
            # Convierte PDF a lista de imágenes
            images = convert_from_path(pdf_path)

            print(f"Procesando {len(images)} páginas con OCR...")
            for i, image in enumerate(images):
                print(f"  - Procesando página {i + 1}...")
                page_text = pytesseract.image_to_string(image, lang=lang)
                text_output.append(page_text)

            return "\n\n".join(text_output)
        except Exception as e:
            print(f"Error en proceso OCR: {e}")
            return ""

    def convert(self, pdf_path, output_format="txt", force_ocr=False):
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"El archivo {pdf_path} no existe.")

        text = ""

        # Estrategia: Intentar nativo primero a menos que se fuerce OCR
        if not force_ocr:
            print("Intentando extracción de texto nativa...")
            text = self.extract_text_native(pdf_path)

        # Heurística simple: Si hay muy poco texto, probablemente sea un escaneo
        if force_ocr or (not force_ocr and len(text.strip()) < 50):
            if not force_ocr:
                print("Texto insuficiente detectado. Cambiando a modo OCR (Escaneo)...")
            else:
                print("Modo OCR forzado...")

            ocr_text = self.extract_text_ocr(pdf_path)
            # Si el OCR devuelve texto, lo usamos. Si no, nos quedamos con lo que había (o vacío)
            if ocr_text.strip():
                text = ocr_text

        if output_format == "md":
            return self._format_as_markdown(text)
        else:
            return text

    def _format_as_markdown(self, text):
        """Formato simple para Markdown."""
        # Aquí se podría añadir lógica para detectar encabezados, listas, etc.
        # Por ahora, envolvemos en un bloque básico o limpiamos saltos de línea excesivos.
        lines = text.split("\n")
        md_lines = []
        for line in lines:
            clean_line = line.strip()
            if clean_line:
                md_lines.append(clean_line + "\n")
            else:
                md_lines.append("\n")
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
