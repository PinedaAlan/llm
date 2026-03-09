import os
import streamlit as st
import chromadb
from google import genai
from google.genai import types
from dotenv import load_dotenv

# Configuración de página de Streamlit
st.set_page_config(
    page_title="Asistente de Servicio al Cliente",
    page_icon="🤖",
    layout="centered"
)

# Cargar variables de entorno
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    st.error("No se encontró GEMINI_API_KEY en el archivo .env. Por favor, asegúrate de configurarlo.")
    st.stop()

# Inicializar cliente de Gemini
try:
    gemini_client = genai.Client(api_key=API_KEY)
except Exception as e:
    st.error(f"Error al inicializar el cliente de Gemini: {e}")
    st.stop()

# Inicializar cliente de ChromaDB
@st.cache_resource
def get_chroma_collection():
    try:
        chroma_client = chromadb.PersistentClient(path="./chroma_db")
        # Aseguramos que usamos la misma colección que en setup_db.py
        collection = chroma_client.get_collection(name="customer_service")
        return collection
    except Exception as e:
        st.error(f"Error al conectar con la base de datos de ChromaDB. ¿Ejecutaste setup_db.py primero? Detalles: {e}")
        return None

collection = get_chroma_collection()

# Función de herramienta para el modelo
def consultar_base_de_datos(consulta: str) -> str:
    """Consulta la base de datos de clientes, productos y políticas."""
    print("consultando base de datos de clientes")
    
    if not collection:
        return "El sistema de base de datos no está disponible actualmente."
        
    try:
        # Realizamos una búsqueda semántica de los documentos más cercanos a la consulta
        results = collection.query(
            query_texts=[consulta],
            n_results=2 # Traeremos los 2 documentos más relevantes
        )
        
        # Extraemos los documentos resultantes
        if results and 'documents' in results and len(results['documents']) > 0:
            context = "\n".join(results['documents'][0])
            return f"He encontrado esta información relevante en la base de datos:\n{context}"
        else:
            return "No encontré información específica en la base de datos sobre eso."
    except Exception as e:
        return f"Error consultando la base de datos: {e}"

# Instrucción de sistema para el modelo
system_instruction = """
Eres un asistente de servicio al cliente virtual estricto para una tienda en línea. 
Tu trabajo es responder EXCLUSIVAMENTE a las preguntas sobre información contenida en la base de datos de la empresa.
Si un usuario pregunta por algo que NO está en la base de datos (incluso si es conocimiento general que conoces), DEBES responder cortésmente: "Lo lamento, no poseo esa información específica en mi base de datos de servicio al cliente".

Instrucciones:
1. Usa siempre un tono amable y profesional.
2. Si la consulta involucra clientes, productos, pedidos o políticas, USA la herramienta 'consultar_base_de_datos'.
3. Si después de llamar a la herramienta no encuentras la información, di que no la posees.
4. NO inventes datos. NO uses conocimiento externo fuera de lo que te provee la herramienta o el contexto básico de saludo.
"""

# Inicializar sesión de Streamlit para el chat
if "messages" not in st.session_state:
    st.session_state.messages = []

# Header UI
st.title("🤖 Chat de Soporte al Cliente")
st.markdown("¡Hola! Soy tu asistente virtual. ¿En qué te puedo ayudar hoy?")

# Mostrar historial de chat visual de la sesión
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Crear la herramienta que se pasa a Gemini
db_tool = types.Tool(
    function_declarations=[
        types.FunctionDeclaration(
            name="consultar_base_de_datos",
            description="Útil para buscar detalles de cuentas de clientes, información de productos, estados de pedidos o políticas de devoluciones y envíos.",
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "consulta": types.Schema(
                        type=types.Type.STRING,
                        description="La pregunta o temas a buscar en la base de datos. Sé lo más descriptivo posible."
                    )
                },
                required=["consulta"]
            )
        )
    ]
)

# Mensajes predefinidos sugeridos
st.markdown("### 💡 Consultas Sugeridas")
col1, col2, col3 = st.columns(3)

sugerencias = [
    "¿Qué especificaciones tiene la Laptop Gamer GX?",
    "¿Cuál es el estado de la cuenta del cliente Juan Pérez?",
    "¿Cuáles son las políticas de devolución?",
    "¿Qué laptops para oficina tienen disponibles?",
    "¿Hay garantía para los audífonos?",
    "¿Dónde están ubicadas las oficinas?"
]

# Variable para capturar el click de una sugerencia
prompt_sugerido = None

with col1:
    if st.button(sugerencias[0]): prompt_sugerido = sugerencias[0]
    if st.button(sugerencias[1]): prompt_sugerido = sugerencias[1]
with col2:
    if st.button(sugerencias[2]): prompt_sugerido = sugerencias[2]
    if st.button(sugerencias[3]): prompt_sugerido = sugerencias[3]
with col3:
    if st.button(sugerencias[4]): prompt_sugerido = sugerencias[4]
    if st.button(sugerencias[5]): prompt_sugerido = sugerencias[5]

st.divider()

# Chat Input
user_input = st.chat_input("Escribe tu pregunta aquí...")

# Definir el prompt final priorizando la sugerencia o el input manual
prompt = user_input if user_input else prompt_sugerido

if prompt:
    # 1. Agregar el mensaje del usuario al historial visual
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 2. Generar respuesta del bot usando el API nativo genai con Function Calling
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        
        # Preparar historial formateado en Content objects de Gemini
        contents = []
        for msg in st.session_state.messages[:-1]: # Todos menos el actual
            role = "user" if msg["role"] == "user" else "model"
            contents.append(types.Content(role=role, parts=[types.Part(text=msg["content"])]))
            
        # Añadir al prompt actual
        contents.append(types.Content(role="user", parts=[types.Part(text=prompt)]))

        try:
            with st.spinner("Pensando..."):
                # Llamada al modelo con config de tools y system_instruction
                response = gemini_client.models.generate_content(
                    model='gemini-2.5-pro',
                    contents=contents,
                    config=types.GenerateContentConfig(
                        system_instruction=system_instruction,
                        temperature=0.3, # Baja temperatura para que sea más fáctico
                        tools=[db_tool],
                    )
                )

                generando_contenido = True
                final_response_text = ""
                
                # Manejar el ciclo por si ocurren llamadas a herramientas (function calling)
                while generando_contenido:
                    part = response.candidates[0].content.parts[0]
                    
                    if part.function_call:
                        # Si el modelo decidió llamar a nuestra función
                        func_name = part.function_call.name
                        if func_name == "consultar_base_de_datos":
                            args = dict(part.function_call.args)
                            consulta_arg = args.get("consulta", prompt)
                            
                            # Imprimimos información visual en Streamlit temporalmente
                            st.info(f"🔍 Consultando la base de datos interna sobre: '{consulta_arg}'")
                            
                            # Ejecutamos la función de python
                            db_result = consultar_base_de_datos(consulta_arg)
                            
                            # Creamos el content object de respuesta a la función
                            function_response = types.Part(
                                function_response=types.FunctionResponse(
                                    name=func_name,
                                    response={"result": db_result}
                                )
                            )
                            
                            # Añadimos la llamada del modelo al historial
                            contents.append(response.candidates[0].content)
                            # Añadimos el resultado de nuestra función al historial
                            contents.append(types.Content(role="user", parts=[function_response]))
                            
                            # Volvemos a llamar al modelo para generar la respuesta en lenguaje natural
                            response = gemini_client.models.generate_content(
                                model='gemini-2.5-pro',
                                contents=contents,
                                config=types.GenerateContentConfig(
                                    system_instruction=system_instruction,
                                    temperature=0.3,
                                )
                            )
                        else:
                            generando_contenido = False
                    else:
                        # Si no hay llamada a función, procesamos el texto final
                        final_response_text = part.text
                        generando_contenido = False

                # Mostrar la respuesta final
                message_placeholder.markdown(final_response_text)
                # Agregar al session state para el historial
                st.session_state.messages.append({"role": "assistant", "content": final_response_text})

        except Exception as e:
            st.error(f"Error generando la respuesta: {e}")
