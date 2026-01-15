# PDFto - Convertidor de PDF a Texto/Markdown

Una herramienta simple y potente para convertir documentos PDF a texto plano (`.txt`) o Markdown (`.md`). Diseñada para ser amigable con IAs y LLMs.

## Características

*   **Detección Inteligente**: Detecta automáticamente si el PDF es texto digital o una imagen escaneada.
*   **Modo OCR Automático**: Si el PDF es una imagen, usa OCR (Tesseract) para extraer el texto.
*   **Formatos de Salida**: Texto plano o Markdown (ideal para alimentar ChatGPT, Claude, etc).
*   **Interfaz CLI Interactiva**: Úsala arrastrando archivos o mediante comandos tradicionales.

---

## 🚀 Descarga y Uso Rápido (macOS)

Si usas macOS, no necesitas instalar Python ni nada complicado.

1.  Ve a la carpeta `releases/macos`.
2.  Descarga el archivo **`PDFto`**.
3.  Dale doble clic.
4.  Se abrirá una terminal. **Arrastra tu archivo PDF dentro** y sigue las instrucciones.

> **Nota:** Si al abrirlo macOS te dice que es de un "desarrollador no identificado", haz clic derecho (Ctrl+Clic) en el archivo y selecciona "Abrir".

---

## 🛠️ Instalación para Desarrolladores (Windows / Linux / macOS)

Si quieres ejecutar el código fuente o compilarlo tú mismo en otro sistema operativo.

### Requisitos Previos

1.  **Python 3.8+**
2.  **Tesseract OCR** (Motor de reconocimiento de texto):
    *   *macOS*: `brew install tesseract tesseract-lang poppler`
    *   *Ubuntu*: `sudo apt-get install tesseract-ocr tesseract-ocr-spa poppler-utils`
    *   *Windows*: 
        1. Descargar instalador de [UB-Mannheim](https://github.com/UB-Mannheim/tesseract/wiki).
        2. Añadir la ruta de instalación al PATH del sistema.
        3. Descargar [Poppler para Windows](https://github.com/oschwartz10612/poppler-windows/releases/) y añadir `bin/` al PATH.

### Pasos

1.  Clona el repositorio:
    ```bash
    git clone https://github.com/tu-usuario/pdfto.git
    cd pdfto
    ```

2.  Crea un entorno virtual e instala dependencias:
    ```bash
    python -m venv venv
    # En Windows: venv\Scripts\activate
    # En macOS/Linux: source venv/bin/activate
    
    pip install -r requirements.txt
    ```

### Uso desde Código Fuente

**Modo Interactivo (Fácil):**
```bash
python src/main.py
```
*(Luego sigue las instrucciones en pantalla)*

**Modo Avanzado (Comandos):**
```bash
python src/main.py ruta/al/archivo.pdf --format md --ocr
```

| Opción | Descripción |
| :--- | :--- |
| `--format [txt/md]` | Formato de salida (Texto o Markdown). |
| `--ocr` | Fuerza el escaneo OCR incluso si el PDF tiene texto. |
| `--output [ruta]` | Especifica dónde guardar el archivo final. |

---

## 📦 Cómo compilar tu propio ejecutable

Si estás en Windows o Linux y quieres crear tu propio archivo `.exe` o binario:

1.  Instala PyInstaller:
    ```bash
    pip install pyinstaller
    ```
2.  Ejecuta el comando de compilación desde la raíz del proyecto:
    ```bash
    pyinstaller --name PDFto --onefile --clean src/main.py
    ```
3.  Tu ejecutable aparecerá en la carpeta `dist/`.
