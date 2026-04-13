#!/usr/bin/env python3
"""
Extractor automático de CLAVES DE RESPUESTAS del final de cada examen.
Busca la sección "Clave de respuestas" y extrae todas las respuestas 1-120.
"""

import re
import os
import json


def extract_answer_key(filepath):
    """Extrae la clave de respuestas del final del examen."""
    print(f"🔍 Buscando clave de respuestas...")

    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    # Buscar sección de clave
    key_start = re.search(r"Clave\s*de\s*respuestas", content, re.IGNORECASE)
    if not key_start:
        print("⚠️ No se encontró clave de respuestas")
        return {}

    # Extraer la parte final desde que empieza la clave
    end_content = content[key_start.start() :]

    # Buscar todos los patrones de respuesta: número + A/B/C/D
    answers = {}

    # Patrones:
    # 1. "1 A", "2 B", "120 D"
    # 2. "1) A", "2) B"
    # 3. Tablas: columna número y columna A/B/C/D
    matches = re.findall(r"(\d{1,3})\s*[.)]?\s*([A-D])", end_content)

    for num_str, letter in matches:
        num = int(num_str)
        if 1 <= num <= 120:
            # Convertir letra a índice: A=0, B=1, C=2, D=3
            ans_idx = ord(letter.upper()) - ord("A")
            answers[num] = ans_idx

    print(f"✅ Encontradas {len(answers)} respuestas en la clave")

    if len(answers) > 50:
        print(
            f"✅ Primera respuesta: 1={chr(answers[1] + ord('A')) if 1 in answers else 'N/A'}"
        )
        print(
            f"✅ Última respuesta: 120={chr(answers[120] + ord('A')) if 120 in answers else 'N/A'}"
        )

    return answers


def apply_answer_key(year):
    """Aplica la clave de respuestas al examen JSON."""
    ocr_path = f"/tmp/ocr_final_{year}.txt"
    exam_path = f"/Users/alephantom/Dev/practicaunam/exams/examen_{year}.json"

    if not os.path.exists(ocr_path) or not os.path.exists(exam_path):
        return

    answers = extract_answer_key(ocr_path)
    if not answers:
        return

    # Cargar examen
    with open(exam_path, "r", encoding="utf-8") as f:
        exam = json.load(f)

    # Aplicar respuestas
    count = 0
    for q in exam["questions"]:
        if q["num"] in answers:
            q["ans"] = answers[q["num"]]
            count += 1

    # Guardar
    with open(exam_path, "w", encoding="utf-8") as f:
        json.dump(exam, f, ensure_ascii=False, indent=2)

    print(f"✅ Añadidas {count} respuestas al examen {year}")


def main():
    years = ["2020", "2021", "2022", "2023", "2024", "2025", "2026"]

    for year in years:
        print(f"\n{'=' * 50}")
        print(f"EXAMEN {year}")
        print("=" * 50)
        apply_answer_key(year)


if __name__ == "__main__":
    main()
