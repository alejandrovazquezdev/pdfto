#!/usr/bin/env python3
"""
Extractor de preguntas del examen UNAM desde archivos de texto OCR.
Maneja el formato de 2 preguntas por página lado a lado (intercalado).
"""

import re
import os
import json


def split_interleaved_line(line):
    """Divide una línea que tiene texto de dos preguntas intercaladas."""
    # Buscar patrones que marcan el fin de la columna izquierda
    splits = [
        r"\s+[A-D][.)]\s+",  # Opciones A) B) etc
        r"\s+\d{2,3}\s+",  # Números grandes
        r"\s+[A-Z][A-ZÁÉÍÓÚÑ]{2,}",  # Palabras mayúsculas largas
        r"\s+\|\s+",  # Tablas
        r"\s+\.+\s+",  # Puntos suspensivos
    ]

    for pattern in splits:
        matches = list(re.finditer(pattern, line))
        if matches and len(matches) >= 2:
            # Punto de corte entre las dos columnas
            cut_pos = matches[1].start()
            left = line[:cut_pos].rstrip()
            right = line[cut_pos:].lstrip()
            return left, right

    # Patrón simple: buscar espacio grande en el medio
    mid = len(line) // 2
    for i in range(max(0, mid - 20), min(len(line) - 1, mid + 20)):
        if line[i] == " " and i + 1 < len(line) and line[i + 1] == " ":
            left = line[:i].rstrip()
            right = line[i:].lstrip()
            if len(left) > 10 and len(right) > 10:
                return left, right

    return line, ""


def extract_all_questions(filepath):
    """Extrae preguntas de un archivo de texto, manejando formato 2 columnas intercaladas."""
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    lines = [l.rstrip() for l in content.split("\n")]

    questions = []
    question_buffer = {}  # clave: número de pregunta, valor: {text: "", options: []}
    active_questions = []

    # Estado
    found_examen = False
    current_subject = ""

    i = 0
    while i < len(lines):
        line = lines[i]

        # Buscar el INICIO del examen muestra (después de las instrucciones)
        if re.search(r"FÍSICA\s+\d+\.", line) and not found_examen:
            found_examen = True
            print(f"  Encontrado inicio de examen en línea {i}")

        if not found_examen:
            i += 1
            continue

        # Buscar ASIGNATURAS
        subject_match = re.match(r"^([A-ZÁÉÍÓÚÑ\s]+)\s*\d*\.*$", line)
        if subject_match and len(line) < 30 and line.isupper():
            current_subject = subject_match.group(1).strip()
            print(f"  Asignatura detectada: {current_subject}")
            i += 1
            continue

        # FIN del examen (clave de respuestas)
        if "Clave de respuestas" in line or len(questions) >= 120:
            break

        # Línea vacía o separador
        if not line.strip() or line.startswith("---") or line.startswith("Guía para"):
            i += 1
            continue

        # Saltar líneas de pie de página
        if re.match(r"^\d+\s+Código de aplicación", line) or re.match(
            r"^\d+\s*$", line
        ):
            i += 1
            continue

        # 1. BUSCAR NÚMEROS DE PREGUNTA
        # Patrón: número seguido de . o )
        question_matches = list(re.finditer(r"(\d+)[.)]\s+", line))

        if question_matches:
            # Si hay dos números en la misma línea = dos preguntas nuevas
            for match in question_matches:
                q_num = int(match.group(1))
                start_pos = match.end()

                # Extraer texto inicial de la pregunta
                remaining_text = line[start_pos:]

                # Ver si esta línea contiene dos preguntas completas
                if len(question_matches) >= 2 and match == question_matches[0]:
                    # Cortar hasta el inicio del siguiente número
                    next_match = question_matches[1]
                    question_text = line[start_pos : next_match.start()].strip()
                else:
                    question_text = remaining_text.strip()

                # Inicializar pregunta
                if q_num not in question_buffer:
                    question_buffer[q_num] = {
                        "num": q_num,
                        "text": question_text,
                        "options": [],
                        "subject": current_subject,
                    }
                    active_questions.append(q_num)
                    print(f"    Detectada pregunta {q_num}")

            i += 1
            continue

        # 2. PROCESAR LÍNEAS NORMALES (contenido de preguntas activas)
        if active_questions:
            # Dividir línea en contenido de izquierda y derecha
            left_part, right_part = split_interleaved_line(line)

            # Procesar primera pregunta activa (izquierda)
            first_q = active_questions[0]
            q = question_buffer[first_q]

            # Buscar opciones en esta parte
            opt_match = re.match(r"^([A-D])[.)]\s*(.+)", left_part)
            if opt_match and len(q["options"]) < 4:
                opt_letter = opt_match.group(1)
                opt_text = opt_match.group(2).strip()
                q["options"].append(f"{opt_letter}) {opt_text}")

                # Si ya tiene 4 opciones, esta pregunta está lista
                if len(q["options"]) == 4:
                    questions.append(q)
                    active_questions.pop(0)
                    print(
                        f"    ✓ Completada pregunta {first_q} (total: {len(questions)})"
                    )
            else:
                # Añadir texto a la pregunta
                if left_part.strip() and not re.match(r"^[A-D][.)]", left_part):
                    q["text"] += " " + left_part.strip()

            # Procesar segunda pregunta activa (derecha) si existe
            if len(active_questions) >= 2 and right_part.strip():
                second_q = active_questions[1]
                q2 = question_buffer[second_q]

                opt_match2 = re.match(r"^([A-D])[.)]\s*(.+)", right_part)
                if opt_match2 and len(q2["options"]) < 4:
                    opt_letter = opt_match2.group(1)
                    opt_text = opt_match2.group(2).strip()
                    q2["options"].append(f"{opt_letter}) {opt_text}")

                    if len(q2["options"]) == 4:
                        questions.append(q2)
                        active_questions.pop(1)
                        print(
                            f"    ✓ Completada pregunta {second_q} (total: {len(questions)})"
                        )
                else:
                    if right_part.strip() and not re.match(r"^[A-D][.)]", right_part):
                        q2["text"] += " " + right_part.strip()

        i += 1

    # Ordenar preguntas por número
    questions = sorted(questions, key=lambda x: x["num"])

    # Limpiar texto de preguntas
    for q in questions:
        q["text"] = re.sub(r"\s+", " ", q["text"]).strip()
        for idx, opt in enumerate(q["options"]):
            q["options"][idx] = re.sub(r"\s+", " ", opt).strip()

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

        print(f"\nProcesando {year} ({filename})...")
        qs = extract_all_questions(filepath)
        print(f"  Extraídas: {len(qs)} preguntas")

        if qs:
            # Ver primeras
            for j, q in enumerate(qs[:3]):
                print(f"    Q{j + 1}: {q['text'][:60]}...")
                for o in q["options"][:2]:
                    print(f"      {o[:50]}")

        # Convertir al formato que espera la aplicación web
        output_questions = []
        for q in qs:
            output_questions.append(
                {
                    "num": q["num"],
                    "question": q["text"],
                    "options": q["options"],
                    "subject": q["subject"],
                    "year": int(year),
                }
            )

        # Guardar
        outfile = os.path.join(output_dir, f"{year}_questions.json")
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
