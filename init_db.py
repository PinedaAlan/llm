import chromadb

def persist_db():
    print("Inicializando la base de datos ChromaDB...")
    client = chromadb.PersistentClient(path="./chroma_db")
    
    # Crear colección
    collection_name = "customer_service"
    try:
        # Intenta eliminar si ya existe para crearla fresca
        client.delete_collection(name=collection_name)
    except:
        pass
    
    collection = client.create_collection(
        name=collection_name, 
        metadata={"hnsw:space": "cosine"}
    )
    
    # Datos de ejemplo (placeholders) enriquecidos
    documents = [
        # Clientes y Cuentas
        "El cliente Juan Pérez (ID: 101) tiene una cuenta Premium activa. Su último pedido fue una Laptop Gamer GX el 15 de marzo.",
        "El cliente Ana Gómez (ID: 102) tiene una cuenta Básica. No tiene pedidos recientes. Su saldo pendiente es de $0.",
        "El cliente Carlos Ruiz (ID: 103) solicitó un reembolso por unos audífonos Bluetooth el día de ayer. El estado del reembolso es 'En proceso'.",
        "La cliente Maria Lopez (ID: 104) es nivel Oro. Tiene acumulados 500 puntos de fidelidad.",
        
        # Productos - Laptops
        "La Laptop Gamer GX tiene 16GB de RAM, 1TB SSD y una tarjeta gráfica RTX 4060. Su precio es $1200 y está disponible en color negro.",
        "La Laptop Office Pro cuenta con procesador i5, 8GB RAM y 512GB SSD. Ideal para trabajo administrativo. Precio: $750.",
        
        # Productos - Accesorios
        "Los Audífonos Bluetooth Noise-Cancel tienen una batería de 40 horas y carga rápida. Disponibles por $150.",
        "El Mouse Ergonómico Silent es inalámbrico, con batería recargable y 5 botones programables. Precio: $45.",
        "Teclado Mecánico RGB con switches brown, retroiluminación personalizable y formato TKL. Precio: $90.",

        # Productos - Audio
        "Parlante Inteligente HomeSound con integración de asistentes de voz y sonido 360 grados. Precio: $120.",

        # Políticas y FAQ
        "Nuestra política de devoluciones permite devolver productos dentro de los 30 días posteriores a la compra, siempre que estén en su empaque original.",
        "Los envíos estándar tardan entre 3 y 5 días hábiles. Los envíos exprés (solo para cuentas Premium) tardan 1 o 2 días hábiles.",
        "Para restablecer la contraseña, el cliente debe ir a la sección 'Mi Cuenta' y pulsar en 'Olvidé mi contraseña'. Recibirá un enlace por correo electrónico.",
        "Contamos con garantía técnica de 1 año para todos los productos electrónicos contra defectos de fábrica.",
        "Nuestras oficinas centrales están ubicadas en Calle Falsa 123, Ciudad de México, abiertas de Lunes a Viernes de 9am a 6pm."
    ]
    
    ids = [f"doc_{i}" for i in range(len(documents))]
    
    # ChromaDB usará su modelo de embedding por defecto para codificar los textos
    collection.add(
        documents=documents,
        ids=ids
    )
    
    print(f"Base de datos {collection_name} inicializada con {len(documents)} documentos persistidos en ./chroma_db")

if __name__ == "__main__":
    persist_db()
