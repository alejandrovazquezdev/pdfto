import os
from io import StringIO
from pdfminer.high_level import extract_text
from pdfminer.layout import LAParams
import pytesseract
from pdf2image import convert_from_path
from PIL import Image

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

    def extract_text_ocr(self, pdf_path, lang='spa'):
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

    def convert(self, pdf_path, output_format='txt', force_ocr=False):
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

        if output_format == 'md':
            return self._format_as_markdown(text)
        else:
            return text

    def _format_as_markdown(self, text):
        """Formato simple para Markdown."""
        # Aquí se podría añadir lógica para detectar encabezados, listas, etc.
        # Por ahora, envolvemos en un bloque básico o limpiamos saltos de línea excesivos.
        lines = text.split('\n')
        md_lines = []
        for line in lines:
            clean_line = line.strip()
            if clean_line:
                md_lines.append(clean_line + "\n")
            else:
                md_lines.append("\n")
        return "".join(md_lines)
