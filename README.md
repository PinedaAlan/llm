# Proyecto: Sistema de Atención al Cliente (Chatbot con IA)

Este proyecto implementa un asistente virtual de servicio al cliente interactivo usando **Streamlit**, **Gemini 2.5 Pro** y una base de datos vectorial local con **ChromaDB**. 

El chatbot puede responder a consultas generales y, gracias al _Function Calling_ de Gemini, buscar información específica de clientes, productos y políticas dentro de la base de datos RAG (Retrieval-Augmented Generation) simulando un entorno de producción real.

## Prerrequisitos
- Python 3.9 o superior instalado.
- Una clave de API válida de Google Gemini ([Google AI Studio](https://aistudio.google.com/app/apikey)).

## Instrucciones de Instalación y Ejecución

Sigue estos pasos en tu terminal/consola para ejecutar el proyecto de principio a fin:

### 1. Clonar o acceder a la carpeta del proyecto
Asegúrate de estar ubicado en la carpeta raíz del proyecto (donde se encuentran estos archivos).

### 2. Crear y activar el entorno virtual
En Windows:
```bash
python -m venv venv
venv\Scripts\activate
```

En macOS/Linux:
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalar dependencias
Con el entorno virtual activado, instala las librerías necesarias ejecutando:
```bash
pip install -r requirements.txt
```

### 4. Configurar la API Key
1. Crea un archivo llamado `.env` en la misma carpeta raíz (puedes usar el archivo `.env.example` como referencia).
2. Añade tu API Key dentro del archivo:
```env
GEMINI_API_KEY="tu_clave_api_aqui"
```

### 5. Poblar la Base de Datos RAG
Antes de iniciar el chat, necesitas inicializar la base de datos de ChromaDB con algunos datos de prueba (clientes y políticas pre-cargados). Ejecuta:
```bash
python init_db.py
```
> **Nota:** Verás un mensaje indicando que la base de datos fue inicializada y los documentos se guardaron en la carpeta `./chroma_db`.

### 6. Ejecutar la Aplicación Web
Finalmente, para levantar la interfaz de usuario con Streamlit:
```bash
streamlit run app.py
```

Esto abrirá automáticamente una nueva pestaña en tu navegador web por defecto con la interfaz del Chat de Soporte al Cliente, listo para interactuar.

---

## Archivos del Proyecto
- `app.py`: El script principal de la interfaz web Streamlit y la lógica del modelo Gemini.
- `setup_db.py`: Script para inicializar la colección y los embeddings locales en ChromaDB.
- `requirements.txt`: Lista de dependencias del proyecto.
- `.env.example`: Ejemplo de configuración de la clave API.
