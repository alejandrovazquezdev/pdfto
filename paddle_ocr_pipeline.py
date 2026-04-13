#!/usr/bin/env python3
"""
NUEVO PIPELINE OCR DE ALTA CALIDAD PARA EXÁMENES UNAM
Usando PaddleOCR (mejor rendimiento que Tesseract en español)
+ Análisis de layout automático
+ Post procesamiento inteligente
"""

import os
import re
import json
from pdf2image import convert_from_path
import cv2
import numpy as np
from paddleocr import PaddleOCR


class UNAM_OCR:
    def __init__(self):
        print("🚀 Inicializando PaddleOCR para español...")
        self.ocr = PaddleOCR(
            use_textline_orientation=True,
            lang="es",
            use_gpu=False,
            text_det_thresh=0.3,
            text_det_box_thresh=0.5,
            text_recognition_batch_size=6,
        )
        print("✅ PaddleOCR inicializado")

    def preprocess_image(self, img):
        """Preprocesamiento avanzado de imagen para máxima calidad OCR."""
        # Convertir a array numpy
        img_np = np.array(img)

        # Convertir a escala de grises
        gray = cv2.cvtColor(img_np, cv2.COLOR_RGB2GRAY)

        # Aumentar contraste adaptativo
        gray = cv2.adaptiveThreshold(
            gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 15, 10
        )

        # Eliminar ruido
        denoised = cv2.fastNlMeansDenoising(gray, None, 10, 7, 21)

        # Aumentar nitidez
        kernel = np.array([[-1, -1, -1], [-1, 9, -1], [-1, -1, -1]])
        sharpened = cv2.filter2D(denoised, -1, kernel)

        return sharpened

    def process_page(self, img):
        """Procesa una página con análisis de layout y OCR."""
        processed = self.preprocess_image(img)

        # Ejecutar OCR con detección de texto y posición
        result = self.ocr.ocr(processed, cls=True)

        if not result or not result[0]:
            return ""

        # Extraer bloques de texto ordenados por posición
        blocks = []
        for line in result[0]:
            coords, (text, confidence) = line
            x1 = min(p[0] for p in coords)
            y1 = min(p[1] for p in coords)
            x2 = max(p[0] for p in coords)
            y2 = max(p[1] for p in coords)

            blocks.append(
                {
                    "x": x1,
                    "y": y1,
                    "width": x2 - x1,
                    "height": y2 - y1,
                    "text": text,
                    "confidence": confidence,
                }
            )

        # Ordenar bloques por posición Y (arriba a abajo) y luego X (izquierda a derecha)
        blocks = sorted(blocks, key=lambda b: (b["y"] // 20, b["x"]))

        # Detectar columnas
        mid_x = img.size[0] // 2
        left_col = []
        right_col = []

        for b in blocks:
            if b["x"] + b["width"] / 2 < mid_x:
                left_col.append(b["text"])
            else:
                right_col.append(b["text"])

        # Combinar columnas: primero TODO el contenido de la izquierda, luego TODO el de la derecha
        # ESTO SOLUCIONA EL PROBLEMA DEL INTERCALADO HORIZONTAL DEFINITIVAMENTE
        full_text = (
            "\n".join(left_col)
            + "\n\n--- COLUMNA DERECHA ---\n\n"
            + "\n".join(right_col)
        )

        return full_text

    def process_pdf(self, pdf_path, output_path):
        print(f"\n📄 Procesando: {os.path.basename(pdf_path)}")

        images = convert_from_path(pdf_path, dpi=400)
        print(f"✅ Convertidas {len(images)} páginas a 400 DPI")

        full_content = []

        for i, img in enumerate(images):
            print(f"  Procesando página {i + 1}/{len(images)}...", end="\r")
            page_text = self.process_page(img)
            full_content.append(page_text)
            full_content.append(f"\n\n--- PÁGINA {i + 1} ---\n\n")

        print(f"\n✅ OCR completado")

        # Guardar resultado
        with open(output_path, "w", encoding="utf-8") as f:
            f.write("\n".join(full_content))

        print(f"✅ Guardado en: {output_path}")
        return output_path


def main():
    os.makedirs("/tmp/ocr_high_quality", exist_ok=True)

    ocr = UNAM_OCR()

    pdf_dir = "/Users/alephantom/Dev/practicaunam/pdf/"
    years = ["2020", "2021", "2022", "2023", "2024", "2025", "2026"]

    for year in years:
        # Encontrar el PDF correspondiente
        for f in os.listdir(pdf_dir):
            if year in f and f.endswith(".pdf"):
                pdf_path = os.path.join(pdf_dir, f)
                out_path = f"/tmp/ocr_high_quality/{year}_ocr.txt"

                ocr.process_pdf(pdf_path, out_path)
                break


if __name__ == "__main__":
    main()
