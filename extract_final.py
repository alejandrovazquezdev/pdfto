#!/usr/bin/env python3
"""
Extractor FINAL que procesa línea por línea y reconstruye todas las 120 preguntas.
Este soluciona el problema de 2 preguntas por página intercaladas horizontalmente.
"""

import re
import os
import json


def extract_all_questions(filepath):
    print(f"  Procesando: {filepath}")

    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    lines = [l.rstrip() for l in content.split("\n")]

    # PASO 1: ENCONTRAR TODOS LOS NÚMEROS DE PREGUNTA Y SUS POSICIONES
    question_positions = []

    for i, line in enumerate(lines):
        # Buscar todos los números de pregunta en esta línea
        matches = list(re.finditer(r"(\d+)[.)]\s+", line))
        for match in matches:
            q_num = int(match.group(1))
            if 1 <= q_num <= 120:  # Solo números de 1 a 120
                question_positions.append(
                    {
                        "num": q_num,
                        "line": i,
                        "start_col": match.start(),
                        "end_col": match.end(),
                        "text": line[match.end() :].strip(),
                    }
                )

    # Ordenar por número de pregunta
    question_positions = sorted(question_positions, key=lambda x: x["num"])

    print(f"  ✅ Encontrados {len(question_positions)} números de pregunta")

    # PASO 2: RECONSTRUIR CADA PREGUNTA LÍNEA POR LÍNEA
    questions = []

    for idx, q in enumerate(question_positions):
        q_num = q["num"]
        start_line = q["line"]

        # Buscar hasta dónde va esta pregunta (hasta la siguiente pregunta o hasta las opciones)
        end_line = start_line + 20  # Límite máximo
        if idx < len(question_positions) - 1:
            next_q_line = question_positions[idx + 1]["line"]
            end_line = min(end_line, next_q_line)

        question_text = q["text"]
        options = []

        # Leer líneas siguientes
        for i in range(start_line + 1, end_line):
            line = lines[i]

            # Si encontramos opciones A) B) C) D), detener el texto de la pregunta
            opt_match = re.match(r"^\s*([A-D])[.)]\s*(.+)", line)
            if opt_match:
                letter = opt_match.group(1)
                opt_text = opt_match.group(2).strip()
                options.append(f"{letter}) {opt_text}")

                # Si ya tenemos las 4 opciones, terminar
                if len(options) == 4:
                    break
                continue

            # Si no es opción, añadir al texto de la pregunta
            if (
                line.strip()
                and not re.match(r"^\s*Código de aplicación", line)
                and not re.match(r"^\s*\d+\s*$", line)
            ):
                question_text += " " + line.strip()

        # Guardar pregunta si tiene 4 opciones
        if len(options) == 4:
            questions.append(
                {
                    "num": q_num,
                    "text": re.sub(r"\s+", " ", question_text).strip(),
                    "options": options,
                    "subject": "",
                }
            )
        else:
            print(f"    ⚠️  Pregunta {q_num}: solo {len(options)} opciones")

    print(f"  ✅ Extraídas {len(questions)} preguntas completas con 4 opciones")

    # Ordenar
    questions = sorted(questions, key=lambda x: x["num"])
    return questions


def main():
    input_dir = "/tmp"
    output_dir = "/Users/alephantom/Dev/practicaunam/txt"
    os.makedirs(output_dir, exist_ok=True)

    files = [
        ("2020", "test_guia_2020.txt"),
        ("2022", "test_guia_2022.txt"),
        ("2023", "test_guia_2023.txt"),
        ("2026", "test_guia_2026.txt"),
    ]

    total = 0
    for year, filename in files:
        filepath = os.path.join(input_dir, filename)
        if not os.path.exists(filepath):
            print(f"No encontrado: {filename}")
            continue

        print(f"\n{'=' * 60}")
        print(f"PROCESANDO EXAMEN {year}")
        print("=" * 60)

        qs = extract_all_questions(filepath)
        print(f"  ✅ TOTAL FINAL {year}: {len(qs)} preguntas")

        if qs:
            print(f"\n  Primeras 5 preguntas:")
            for j, q in enumerate(qs[:5]):
                print(f"    {q['num']}. {q['text'][:70]}...")
                print(f"       {q['options'][0][:50]}")
                print(f"       {q['options'][1][:50]}")
                print()

        # Convertir al formato app
        output_questions = []
        for q in qs:
            subject = "general"
            output_questions.append(
                {
                    "id": f"UNAM_{year}_{q['num']}",
                    "subject": subject,
                    "year": int(year),
                    "topic": "Examen oficial",
                    "text": q["text"],
                    "opts": q["options"],
                    "ans": -1,
                    "exp": "",
                }
            )

        # Guardar
        outfile = os.path.join(output_dir, f"{year}_questions_FINAL.json")
        with open(outfile, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "year": year,
                    "count": len(output_questions),
                    "questions": output_questions,
                },
                f,
                ensure_ascii=False,
                indent=2,
            )

        total += len(qs)

    print(f"\n{'=' * 60}")
    print(f"TOTAL GENERAL DE PREGUNTAS EXTRAÍDAS: {total}")
    print("=" * 60)


if __name__ == "__main__":
    main()
