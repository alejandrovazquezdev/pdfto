# PDFto - Convertidor de PDF a Texto/Markdown

Una herramienta CLI simple pero potente para convertir documentos PDF a texto plano o Markdown. Detecta automáticamente si el PDF es un archivo de texto nativo o un escaneo (imagen) y aplica OCR cuando es necesario.

## Características

*   **Conversión Dual**: Soporta salidas en `.txt` y `.md`.
*   **Detección Inteligente**: Intenta extraer texto nativo primero. Si detecta que el archivo es un escaneo (poco o nulo texto extraído), cambia automáticamente a OCR.
*   **Soporte OCR**: Utiliza Tesseract para extraer texto de imágenes dentro del PDF.

## Requisitos Previos

Necesitas tener instaladas las siguientes herramientas en tu sistema (fuera de Python):

1.  **Tesseract OCR**: El motor de reconocimiento óptico de caracteres.
    *   *macOS*: `brew install tesseract tesseract-lang`
    *   *Ubuntu/Debian*: `sudo apt-get install tesseract-ocr tesseract-ocr-spa`
    *   *Windows*: Descargar el instalador desde [UB-Mannheim](https://github.com/UB-Mannheim/tesseract/wiki).
2.  **Poppler**: Necesario para `pdf2image`.
    *   *macOS*: `brew install poppler`
    *   *Ubuntu/Debian*: `sudo apt-get install poppler-utils`
    *   *Windows*: Descargar binarios y añadir al PATH.

## Instalación

1.  **Clona el repositorio** o descarga los archivos.
2.  **Configura el entorno** (se incluye un script automático si lo prefieres, o hazlo manual):

    *Creación manual del entorno virtual:*
    ```bash
    python -m venv venv
    source venv/bin/activate  # En Windows: venv\Scripts\activate
    pip install -r requirements.txt
    ```

## Uso

Puedes ejecutar la herramienta activando el entorno virtual o llamando al python del entorno directamente.

### Sintaxis Básica

```bash
./venv/bin/python main.py archivo.pdf [opciones]
```

### Ejemplos Probados

**1. Conversión básica (detecta automáticamente si necesita OCR):**
```bash
./venv/bin/python main.py documento.pdf
```
*Genera `documento.txt`*

**2. Convertir a Markdown (ideal para LLMs):**
```bash
./venv/bin/python main.py reporte.pdf --format md
```
*Genera `reporte.md`. Este formato es excelente para pasarle el contenido a ChatGPT, Claude u otras IAs.*

**3. Forzar OCR (útil para documentos escaneados/imágenes):**
```bash
./venv/bin/python main.py escaneo.pdf --ocr
```

**4. Especificar nombre de salida:**
```bash
./venv/bin/python main.py entrada.pdf --output resultado_final.txt
```

## Estructura del Proyecto

*   `main.py`: Script principal de entrada CLI.
*   `converter.py`: Lógica de negocio (clase `PDFConverter`) que maneja la extracción nativa y OCR.
*   `requirements.txt`: Lista de librerías de Python necesarias (`pdfminer.six`, `pytesseract`, `pdf2image`, `Pillow`).
