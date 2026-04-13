#!/usr/bin/env python3
"""
Extractor avanzado que procesa página por página y divide columnas correctamente.
"""

import re
import os
import json


def get_page_blocks(filepath):
    """Divide el archivo en bloques de página usando los separadores '---'."""
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    pages = re.split(r"^---\s*$", content, flags=re.MULTILINE)
    exam_pages = []

    # Buscar páginas que contienen el examen
    found_start = False
    for i, page in enumerate(pages):
        if "Examen muestra" in page and i > 10:
            found_start = True
        if "Clave de respuestas" in page:
            break
        if found_start and page.strip():
            exam_pages.append(page.strip())

    print(f"  Encontradas {len(exam_pages)} páginas de examen")
    return exam_pages


def split_page_columns(page_text):
    """Divide una página de examen en dos columnas (izquierda y derecha)."""
    lines = [l.rstrip() for l in page_text.split("\n") if l.strip()]

    # La columna izquierda termina cuando aparecen opciones A) B) etc
    # o cuando hay un salto grande en el texto
    left_column = []
    right_column = []

    # Buscar el punto de corte en toda la página
    split_found = False
    for i, line in enumerate(lines):
        # Buscar patrones que indican el inicio de la columna derecha
        right_start = (
            re.search(r"^\s*\d+[.)]\s+", line)
            or re.search(r"^\s*[A-D][.)]\s+", line)
            or re.search(r"[A-ZÁÉÍÓÚÑ\s]{10,}\s+\d+\s*$", line)
        )

        if right_start and i > 5 and not split_found:
            # Este es el límite entre columnas
            split_found = True

        if not split_found:
            left_column.append(line)
        else:
            right_column.append(line)

    # Si no se encontró corte, dividir aproximadamente
    if not split_found and len(lines) > 10:
        mid = len(lines) // 2
        left_column = lines[:mid]
        right_column = lines[mid:]

    return "\n".join(left_column), "\n".join(right_column)


def extract_questions_from_column(text, start_num, subject=""):
    """Extrae preguntas de una única columna de texto."""
    questions = []
    lines = [l.rstrip() for l in text.split("\n") if l.strip()]

    current_q = None
    options = []
    buffer = []

    i = 0
    while i < len(lines):
        line = lines[i]

        # Buscar número de pregunta
        q_match = re.match(r"^(\d+)[.)]\s*(.*)", line)
        if q_match:
            # Guardar pregunta anterior
            if current_q and len(options) >= 4:
                questions.append(
                    {
                        "num": int(current_q["num"]),
                        "text": " ".join(current_q["text"]).strip(),
                        "options": options[:4],
                        "subject": subject,
                    }
                )

            num = int(q_match.group(1))
            text_part = q_match.group(2).strip()
            current_q = {"num": num, "text": [text_part]}
            options = []
            i += 1
            continue

        # Buscar opciones
        opt_match = re.match(r"^([A-D])[.)]\s*(.+)", line)
        if opt_match and current_q:
            letter = opt_match.group(1)
            opt_text = opt_match.group(2).strip()
            options.append(f"{letter}) {opt_text}")
            i += 1
            continue

        # Texto continuo de pregunta
        if current_q and len(options) == 0:
            current_q["text"].append(line.strip())

        i += 1

    # Guardar última pregunta
    if current_q and len(options) >= 4:
        questions.append(
            {
                "num": int(current_q["num"]),
                "text": " ".join(current_q["text"]).strip(),
                "options": options[:4],
                "subject": subject,
            }
        )

    return questions


def extract_all_questions(filepath):
    pages = get_page_blocks(filepath)
    all_questions = []

    for page_num, page in enumerate(pages):
        left, right = split_page_columns(page)

        # Extraer de columna izquierda
        q_left = extract_questions_from_column(left, len(all_questions))

        # Extraer de columna derecha
        q_right = extract_questions_from_column(right, len(all_questions) + len(q_left))

        page_questions = q_left + q_right
        all_questions.extend(page_questions)

        print(
            f"    Página {page_num + 1}: {len(q_left)} + {len(q_right)} = {len(page_questions)} preguntas"
        )

    # Limpiar y ordenar
    all_questions = sorted(all_questions, key=lambda x: x["num"])

    # Limpiar texto
    for q in all_questions:
        q["text"] = re.sub(r"\s+", " ", q["text"]).strip()
        for idx, opt in enumerate(q["options"]):
            q["options"][idx] = re.sub(r"\s+", " ", opt).strip()

    return all_questions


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

        print(f"\nProcesando {year} ({filename})...")
        qs = extract_all_questions(filepath)
        print(f"  Extraídas: {len(qs)} preguntas")

        if qs:
            # Ver primeras
            for j, q in enumerate(qs[:3]):
                print(f"    Q{q['num']}: {q['text'][:60]}...")
                for o in q["options"][:2]:
                    print(f"      {o[:50]}")

        # Convertir al formato que espera la aplicación web
        output_questions = []
        for q in qs:
            subject = q["subject"].lower() if q["subject"] else "general"
            subject = (
                subject.replace("á", "a")
                .replace("é", "e")
                .replace("í", "i")
                .replace("ó", "o")
                .replace("ú", "u")
            )

            output_questions.append(
                {
                    "id": f"EXT_{year}_{q['num']}",
                    "subject": subject,
                    "year": int(year),
                    "topic": "Extraída",
                    "text": q["text"],
                    "opts": q["options"],
                    "ans": -1,
                    "exp": "",
                }
            )

        # Guardar
        outfile = os.path.join(output_dir, f"{year}_questions_v2.json")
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

    print(f"\n{'=' * 50}")
    print(f"Total: {total} preguntas extraídas")


if __name__ == "__main__":
    main()
