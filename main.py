import sqlite3
import json
import time
import os
from dotenv import load_dotenv
from scrapegraphai.graphs import SmartScraperGraph
from database import init_db, guardar_auditoria, DB_NAME

load_dotenv()

GRAPH_CONFIG = {
    "llm": {
        "api_key": os.getenv("GEMINI_API_KEY"),  
        "model": "google_genai/gemini-2.5-flash",
        "model_tokens": 128000,
    },
    "verbose": False,  
    "headless": True
}

PROMPT_AUDITORIA = """
Analiza la estructura y el contenido de esta página web como si fueras un desarrollador senior y experto en conversión (CRO). 
Extrae la siguiente información y estructúrala strictly en un formato JSON:
1. nombre_empresa: Nombre del negocio.
2. contacto: Un objeto con 'email', 'telefono' y 'redes_sociales'.
3. tiene_ecommerce: Verdadero o falso (si vende directamente en la web).
4. puntos_debiles: Una lista con un máximo de 3 problemas técnicos o visuales que notes (diseño antiguo, falta de llamados a la acción, textos confusos, etc.).
5. propuesta_mejora: Una frase breve que comience con un verbo en infinitivo (por ejemplo: 'rediseñar la landing page para optimizar la conversión') explicando cómo nuestra agencia podría ayudarles a facturar más.
"""


def registrar_urls_iniciales(urls):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    for url in urls:
        try:
            cursor.execute("INSERT OR IGNORE INTO leads (url) VALUES (?)", (url,))
        except Exception as e:
            print(f"❌ Error al registrar URL {url}: {e}")
    conn.commit()
    conn.close()

def obtener_leads_pendientes():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT url FROM leads WHERE estado = 'pendiente'")
    rows = cursor.fetchall()
    conn.close()
    return [row[0] for row in rows]

def marcar_lead_error(url):
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("UPDATE leads SET estado = 'error' WHERE url = ?", (url,))
        conn.commit()
        conn.close()
        print(f"⚠️ Estado de {url} actualizado a 'error' en BD.")
    except Exception as e:
        print(f"❌ Error al marcar {url} como error en BD: {e}")

def ejecutar_pipeline():
    init_db()

    urls_a_probar = [
        "https://v0-pixelweb.vercel.app",
    ]
    
    print("📥 Registrando nuevas URLs en la cola...")
    registrar_urls_iniciales(urls_a_probar)
    

    cola_procesamiento = obtener_leads_pendientes()
    
    if not cola_procesamiento:
        print("☕ ¡No hay URLs pendientes por auditar en la base de datos!")
        return

    print(f"📋 Encontradas {len(cola_procesamiento)} URLs listas para auditar.\n")

    for url in cola_procesamiento:
        print(f"🔍 Auditando: {url}")
        
        try:
            scraper = SmartScraperGraph(
                prompt=PROMPT_AUDITORIA,
                source=url,
                config=GRAPH_CONFIG
            )
            
            resultado = scraper.run()
            
            guardar_auditoria(url, resultado)
            
            time.sleep(2)
            
        except Exception as e:
            print(f"💥 Error crítico procesando {url}: {e}")
            marcar_lead_error(url)
            print("Saltando a la siguiente URL...\n")
            continue

    print("\n🏁 Proceso de auditoría finalizado.")

if __name__ == "__main__":
    ejecutar_pipeline()