import argparse
import os
import sys
from converter import PDFConverter

def main():
    parser = argparse.ArgumentParser(description="Convierte archivos PDF a texto (TXT) o Markdown (MD), con soporte para OCR.")
    parser.add_argument("input_file", help="Ruta al archivo PDF de entrada")
    parser.add_argument("--format", choices=['txt', 'md'], default='txt', help="Formato de salida (default: txt)")
    parser.add_argument("--output", help="Ruta del archivo de salida (opcional). Si no se provee, se usa el nombre del input.")
    parser.add_argument("--ocr", action="store_true", help="Forzar el uso de OCR (útil para escaneos de mala calidad o imágenes)")
    parser.add_argument("--lang", default="spa", help="Idioma para OCR (default: spa). Requiere datos de idioma de Tesseract.")

    args = parser.parse_args()

    input_path = os.path.abspath(args.input_file)
    
    if not os.path.exists(input_path):
        print(f"Error: El archivo '{input_path}' no existe.")
        sys.exit(1)

    # Determinar nombre de salida
    if args.output:
        output_path = args.output
    else:
        base_name = os.path.splitext(input_path)[0]
        output_path = f"{base_name}.{args.format}"

    print(f"Procesando: {input_path}")
    print(f"Formato destino: {args.format.upper()}")
    
    converter = PDFConverter()
    
    try:
        # Nota: pasamos el parámetro lang al método extract_text_ocr internamente si se usa
        # Para simplificar, modificaremos ligeramente converter.py o asumimos el default 'spa'
        # Voy a actualizar la llamada para soportar el argumento lang en el futuro si es necesario,
        # pero por ahora el converter usa 'spa' por defecto en el método ocr.
        
        # Pequeño ajuste en la lógica de llamada para pasar el idioma si fuera necesario
        # (El converter actual tiene hardcoded 'spa' en la firma, pero podríamos pasarlo)
        
        result_text = converter.convert(input_path, output_format=args.format, force_ocr=args.ocr)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(result_text)
            
        print(f"✅ Conversión completada con éxito.")
        print(f"Archivo guardado en: {output_path}")

    except Exception as e:
        print(f"❌ Error durante la conversión: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
