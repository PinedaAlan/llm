from openai import OpenAI

client = OpenAI()

# Detectar intención
def detectar_intencion(texto):
    texto = texto.lower()
    
    if any(p in texto for p in ["problema", "error", "falla", "no funciona"]):
        return "soporte"
    elif any(p in texto for p in ["comprar", "precio", "recomienda", "producto"]):
        return "ventas"
    elif any(p in texto for p in ["pedido", "orden", "envio", "estatus"]):
        return "seguimiento"
    elif any(p in texto for p in ["hola", "buenas"]):
        return "saludo"
    else:
        return "general"

# Simulación de acciones
def acciones_simuladas(intencion):
    if intencion == "seguimiento":
        print("🔍 Consultando estado del pedido...")
    elif intencion == "soporte":
        print("🛠️ Revisando el problema reportado...")
    elif intencion == "ventas":
        print("🛍️ Buscando productos recomendados...")

# Chatbot principal
def chatbot():
    print("🤖 Chatbot de Atención al Cliente")
    print("Escribe 'salir' para terminar\n")
    
    while True:
        user_input = input("Cliente: ")
        
        if user_input.lower() == "salir":
            print("Bot: ¡Gracias por contactarnos! Que tengas un excelente día 👋")
            break
        
        # Detectar intención
        intencion = detectar_intencion(user_input)
        
        # Simular acción
        acciones_simuladas(intencion)

        # Contexto
        contexto = f"""
        Tipo de consulta: {intencion}
        
        Instrucciones:
        - Si es soporte: responde con empatía y solución clara
        - Si es ventas: recomienda productos de forma breve
        - Si es seguimiento: da estado de pedido simulado
        - Si es saludo: responde cordialmente
        - Sé claro, breve y profesional
        """

        # Llamada a OpenAI
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "Eres un agente de atención al cliente profesional y amable."},
                {"role": "system", "content": contexto},
                {"role": "user", "content": user_input}
            ]
        )

        print("Bot:", response.choices[0].message.content)


if __name__ == "__main__":
    chatbot()