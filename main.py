import os
import sys
import textwrap
from dotenv import load_dotenv

# === SDK LEGACY ===
# Nota: estás usando el SDK legacy por decisión explícita.
# Si en tu entorno marca deprecations, migra al cliente nuevo.
import openai

# ================== CONFIG ==================
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    print("ERROR: Falta OPENAI_API_KEY en tu .env")
    sys.exit(1)

openai.api_key = OPENAI_API_KEY
MODEL = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo").strip()

SYSTEM_PROMPT = (
    "Eres un asistente experto en redacción en español. "
    "Eres claro, conciso y mejoras la calidad del texto sin inventar datos."
)

# ================== CORE ==================
def call_chat(messages, temperature=0.7, max_tokens=800):
    """Wrapper minimalista del endpoint legacy ChatCompletion."""
    resp = openai.ChatCompletion.create(
        model=MODEL,
        messages=messages,
        temperature=float(temperature),
        max_tokens=int(max_tokens),
        n=1,
    )
    return resp.choices[0].message["content"].strip()

def generate_text(topic, words=200, tone="neutral"):
    """Genera texto a partir de un tema/idea."""
    user_prompt = textwrap.dedent(f"""
    Genera un texto en español, de ~{words} palabras, tono {tone}.
    No hagas listas a menos que sean necesarias. Mantén coherencia y fluidez.
    Tema/idea: {topic}
    """).strip()

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt},
    ]
    return call_chat(messages, temperature=0.8, max_tokens=1000)

def improve_text(raw_text, target_tone="neutral"):
    """Corrige gramática y estilo; devuelve SOLO el texto mejorado."""
    user_prompt = textwrap.dedent(f"""
    Reescribe el siguiente texto en español corrigiendo gramática, puntuación y estilo.
    Mantén el significado. Ajusta suavemente el tono hacia "{target_tone}".
    Devuelve solo el texto corregido, sin explicaciones ni comillas.

    TEXTO:
    {raw_text}
    """).strip()

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt},
    ]
    return call_chat(messages, temperature=0.4, max_tokens=1200)

# ================== CLI ==================
def read_multiline_until(end_token="END"):
    """
    Captura entrada multilínea hasta que el usuario escriba una línea EXACTA igual a end_token.
    Instrucción clara y tonta para evitar errores en calificación.
    """
    print(f"(Escribe tu texto. Cuando termines, escribe una línea con solo '{end_token}' y presiona Enter.)")
    lines = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line.strip() == end_token:
            break
        lines.append(line)
    return "\n".join(lines).strip()

def menu():
    print("\n=== Writing Assistant (CLI - SDK legacy) ===")
    print("1) Generar texto a partir de un tema/idea")
    print("2) Corregir gramática y estilo de un texto")
    print("3) Salir")

def main():
    while True:
        menu()
        opt = input("Selecciona una opción (1-3): ").strip()

        if opt == "1":
            topic = input("Tema/idea: ").strip()
            if not topic:
                print("Error: tema vacío.")
                continue

            try:
                words = int(input("Aproximado de palabras (ej. 150-300): ").strip() or "200")
            except ValueError:
                words = 200

            tone = input("Tono (neutral/formal/informal/persuasivo/narrativo). Default: neutral: ").strip() or "neutral"

            print("\nGenerando...\n")
            try:
                out = generate_text(topic, words=words, tone=tone)
                print("----- SALIDA -----\n")
                print(out)
                print("\n------------------\n")
            except Exception as e:
                print(f"ERROR al generar: {e}")

        elif opt == "2":
            print("\nPega tu texto a corregir.")
            raw = read_multiline_until(end_token="END")
            if not raw:
                print("Error: texto vacío.")
                continue
            tone = input("Tono objetivo (neutral/formal/informal/persuasivo/narrativo). Default: neutral: ").strip() or "neutral"

            print("\nCorrigiendo...\n")
            try:
                out = improve_text(raw, target_tone=tone)
                print("----- SALIDA -----\n")
                print(out)
                print("\n------------------\n")
            except Exception as e:
                print(f"ERROR al corregir: {e}")

        elif opt == "3":
            print("Adiós.")
            break
        else:
            print("Opción inválida.")

if __name__ == "__main__":
    main()
