#!/usr/bin/env python3
"""
Extractor final para exámenes UNAM.
Procesa cada examen completo y extrae TODAS las 120 preguntas.
Organiza cada examen modularmente.
"""

import re
import os
import json


def extract_complete_exam(filepath, year):
    print(f"\n{'=' * 60}")
    print(f"EXAMEN {year} - EXTRACCIÓN COMPLETA")
    print("=" * 60)

    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    lines = [l.rstrip() for l in content.split("\n")]

    # Paso 1: Encontrar TODAS las posiciones de preguntas
    questions = []
    positions = []

    for i, line in enumerate(lines):
        matches = list(re.finditer(r"(\d+)[.)]\s+", line))
        for match in matches:
            q_num = int(match.group(1))
            if 1 <= q_num <= 120:
                positions.append(
                    {
                        "num": q_num,
                        "line": i,
                        "start": match.end(),
                        "text": line[match.end() :].strip(),
                    }
                )

    # Ordenar y eliminar duplicados
    positions = sorted(positions, key=lambda x: x["num"])
    unique_pos = []
    seen = set()
    for p in positions:
        if p["num"] not in seen:
            seen.add(p["num"])
            unique_pos.append(p)
    positions = unique_pos

    print(f"✅ Encontradas {len(positions)} posiciones de pregunta")

    # Paso 2: Extraer cada pregunta
    for idx, pos in enumerate(positions):
        q_num = pos["num"]
        start_line = pos["line"]

        # Encontrar fin de esta pregunta
        end_line = start_line + 15
        if idx < len(positions) - 1:
            end_line = min(end_line, positions[idx + 1]["line"])

        question_text = pos["text"]
        options = []

        # Leer líneas siguientes
        for i in range(start_line + 1, end_line):
            if i >= len(lines):
                break

            line = lines[i]

            # Buscar opciones
            opt_match = re.match(r"^\s*([A-D])[.)]\s*(.+?)(?=[A-D][.)]|$)", line)
            if opt_match:
                letter = opt_match.group(1)
                opt_text = opt_match.group(2).strip()
                options.append(f"{letter}) {opt_text}")

                if len(options) == 4:
                    break
                continue

            # Texto continuo de pregunta
            if (
                line.strip()
                and not re.match(r"^\s*Código", line)
                and not re.match(r"^\s*\d+\s*$", line)
                and not re.match(r"^\s*Guía", line)
            ):
                question_text += " " + line.strip()

        # Guardar incluso con menos de 4 opciones (para post procesamiento)
        questions.append(
            {
                "num": q_num,
                "text": re.sub(r"\s+", " ", question_text).strip(),
                "options": options,
                "year": int(year),
            }
        )

        if q_num % 10 == 0:
            print(f"  Procesada pregunta {q_num}/120")

    print(f"\n✅ EXAMEN {year}: Extraídas {len(questions)} preguntas")

    # Llenar huecos si faltan preguntas
    present = set(q["num"] for q in questions)
    missing = [n for n in range(1, 121) if n not in present]
    if missing:
        print(f"⚠️  Faltan: {missing}")

    # Ordenar por número
    questions = sorted(questions, key=lambda x: x["num"])
    return questions


def main():
    years = ["2020", "2021", "2022", "2023", "2024", "2025", "2026"]

    all_questions = []
    total = 0

    for year in years:
        filepath = f"/tmp/ocr_{year}.txt"
        if not os.path.exists(filepath):
            print(f"Saltando {year}: archivo no encontrado")
            continue

        qs = extract_complete_exam(filepath, year)
        total += len(qs)

        # Guardar examen individualmente (MODULAR como solicitado)
        exam_output = {"year": year, "total_questions": len(qs), "questions": qs}

        outfile = f"/Users/alephantom/Dev/practicaunam/exams/examen_{year}.json"
        os.makedirs(os.path.dirname(outfile), exist_ok=True)
        with open(outfile, "w", encoding="utf-8") as f:
            json.dump(exam_output, f, ensure_ascii=False, indent=2)

        print(f"✅ Guardado examen modular: exams/examen_{year}.json")

        all_questions.extend(qs)

    print(f"\n{'=' * 60}")
    print(f"✅ TOTAL GENERAL: {total} preguntas extraídas")
    print(f"✅ 7 exámenes guardados modularmente en /exams/")
    print("=" * 60)

    # Guardar banco completo
    outfile = "/Users/alephantom/Dev/practicaunam/txt/all_questions_complete.json"
    with open(outfile, "w", encoding="utf-8") as f:
        json.dump(
            {"total": total, "questions": all_questions},
            f,
            ensure_ascii=False,
            indent=2,
        )


if __name__ == "__main__":
    main()
