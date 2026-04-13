import argparse
import os
import sys
from converter_module import PDFConverter


def main():
    parser = argparse.ArgumentParser(
        description="Convierte archivos PDF a texto (TXT), Markdown (MD) o PDF de imágenes, con soporte para OCR."
    )
    parser.add_argument("input_file", nargs="?", help="Ruta al archivo PDF de entrada")
    parser.add_argument(
        "--format",
        choices=["txt", "md", "pdf-img", "png"],
        default="txt",
        help="Formato de salida (default: txt)",
    )
    parser.add_argument(
        "--output",
        help="Ruta del archivo de salida (opcional). Si no se provee, se usa el nombre del input.",
    )
    parser.add_argument(
        "--ocr",
        action="store_true",
        help="Forzar el uso de OCR (útil para escaneos de mala calidad o imágenes)",
    )
    parser.add_argument(
        "--lang",
        default="spa",
        help="Idioma para OCR (default: spa). Requiere datos de idioma de Tesseract.",
    )
    parser.add_argument(
        "--dpi",
        type=int,
        default=200,
        help="DPI para conversión a PDF imagen (default: 200)",
    )

    args = parser.parse_args()

    # Si se proporciona un archivo como argumento, modo no interactivo
    if args.input_file:
        input_path = args.input_file.strip("'").strip(
            '"'
        )  # Limpiar comillas si las hay
        run_conversion(
            os.path.abspath(input_path), args.output, args.format, args.ocr, args.dpi
        )
        return

    # Modo Interactivo (CLI) - Se activa al abrir sin argumentos
    print("=== PDFto: Convertidor de PDF ===")
    print("Consejo: Puedes arrastrar y soltar el archivo aquí.")

    while True:
        try:
            raw_input = input(
                "\nIntroduce la ruta del archivo PDF (o 'q' para salir): "
            ).strip()
            if raw_input.lower() == "q":
                sys.exit(0)

            # Limpiar comillas que a veces añaden los sistemas al arrastrar
            input_path = raw_input.strip("'").strip('"')

            if not input_path:
                continue

            if not os.path.exists(input_path):
                print(f"❌ Error: El archivo no existe: {input_path}")
                continue

            # Preguntar formato
            fmt_input = (
                input("¿Formato de salida? (txt/md/pdf-img/png) [default: txt]: ")
                .strip()
                .lower()
            )
            if fmt_input == "md":
                target_format = "md"
            elif fmt_input == "pdf-img":
                target_format = "pdf-img"
            elif fmt_input == "png":
                target_format = "png"
            else:
                target_format = "txt"

            # Preguntar OCR
            ocr_input = (
                input("¿Forzar OCR (escaneo)? (s/n) [default: n]: ").strip().lower()
            )
            usar_ocr = ocr_input.startswith("s") or ocr_input.startswith("y")

            # Preguntar DPI si es conversión a imagen
            dpi = 200
            if target_format in ["pdf-img", "png"]:
                dpi_input = input(
                    "¿DPI para la conversión? (100-300) [default: 200]: "
                ).strip()
                if dpi_input.isdigit():
                    dpi = int(dpi_input)
                    if dpi < 100:
                        dpi = 100
                    elif dpi > 300:
                        dpi = 300

            run_conversion(
                os.path.abspath(input_path), None, target_format, usar_ocr, dpi
            )

            print("\n------------------------------------------------")

        except KeyboardInterrupt:
            print("\nSaliendo...")
            sys.exit(0)
        except Exception as e:
            print(f"❌ Error inesperado: {e}")


def run_conversion(input_path, output_path, fmt, ocr, dpi=200):
    if not os.path.exists(input_path):
        print(f"Error: El archivo '{input_path}' no existe.")
        return

    # Determinar nombre de salida si no se provee
    if output_path:
        final_output_path = output_path
    else:
        base_name = os.path.splitext(input_path)[0]
        if fmt == "pdf-img":
            final_output_path = f"{base_name}_imagen.pdf"
        elif fmt == "png":
            final_output_path = f"{base_name}_png"
        else:
            final_output_path = f"{base_name}.{fmt}"

    print(f"Procesando: {input_path}")
    print(f"Formato destino: {fmt.upper()}")

    converter = PDFConverter()

    try:
        if fmt == "pdf-img":
            # Conversión a PDF de imágenes
            converter.convert_to_image_pdf(input_path, final_output_path, dpi=dpi)
        elif fmt == "png":
            # Conversión a imágenes PNG
            converter.convert_to_png(input_path, final_output_path, dpi=dpi)
        else:
            # Conversión a texto (txt o md)
            result_text = converter.convert(
                input_path, output_format=fmt, force_ocr=ocr, dpi=dpi
            )
            with open(final_output_path, "w", encoding="utf-8") as f:
                f.write(result_text)
            print(f"✅ Conversión completada con éxito.")
            print(f"Archivo guardado en: {final_output_path}")

    except Exception as e:
        print(f"❌ Error durante la conversión: {e}")
        # No lanzamos error aquí para mantener el bucle vivo en modo interactivo


if __name__ == "__main__":
    main()
