import os
from openai import OpenAI
import streamlit as st
from dotenv import load_dotenv




# configuracion de la API
load_dotenv()
client = OpenAI(
                api_key=""
)

response = client.responses.create(
                model="gpt-5-nano",
                input="write a haiku about ai",
                store=True,
)

print(response.output_text);

# configuracion de la interfaz de streamlit
st.set_page_config(page_title="Tutor Virtual IA", page_icon="🎓")
st.title("🎓 Tutor Inteligente Adaptativo")
st.markdown("Bienvenido. Explícame qué concepto quieres aprender o en qué tarea necesitas ayuda.")


SISTEMA_PROMPT = """
Eres un tutor virtual experto y empático. Tu objetivo no es dar la respuesta directa, sino:
1. Descomponer conceptos complejos en partes simples.
2. Hacer preguntas guía para que el estudiante llegue a la solución.
3. Adaptar tu lenguaje al nivel del estudiante (detectado por su forma de escribir).
4. Si el estudiante comete un error, explícale el 'por qué' de forma constructiva.
Usa formato Markdown para que las explicaciones sean visuales y claras.
"""

# Inicializar historial de chat
if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "system", "content": SISTEMA_PROMPT}]

# Mostrar mensajes previos
for message in st.session_state.messages:
    if message["role"] != "system":
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

# logica de interaccion
if prompt := st.chat_input("¿En qué puedo ayudarte hoy?"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        stream = client.chat.completions.create(
            model="gpt-5-nano", 
            messages=st.session_state.messages,
            stream=True,
        )
        response = st.write_stream(stream)
    
    st.session_state.messages.append({"role": "assistant", "content": response})
