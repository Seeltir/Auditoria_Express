import sqlite3
import smtplib
import time
import random
import os
import json
from dotenv import load_dotenv  
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from database import DB_NAME

load_dotenv()

SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
EMAIL_EMISOR = os.getenv("EMAIL_EMISOR")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
AGENCIA_NOMBRE = os.getenv("AGENCIA_NOMBRE")
REMITENTE_NOMBRE = os.getenv("REMITENTE_NOMBRE")
REMITENTE_CARGO = os.getenv("REMITENTE_CARGO")

if not all([EMAIL_EMISOR, EMAIL_PASSWORD, AGENCIA_NOMBRE, REMITENTE_NOMBRE, REMITENTE_CARGO]):
    raise ValueError("❌ Error: Faltan variables esenciales en el archivo .env")

ASUNTOS_VARIADOS = [
    "Nota rápida sobre la web de {nombre}",
    "Pregunta corta sobre el diseño de {nombre}",
    "Detalle técnico en el sitio web de {nombre}",
    "Mejoras de conversión para {nombre}"
]

def generar_cuerpo_correo(nombre_empresa, puntos_debiles_json, propuesta):
    ruta_script = os.path.dirname(os.path.abspath(__file__))
    ruta_plantilla = os.path.join(ruta_script, "plantilla_correo.txt")
    
    with open(ruta_plantilla, "r", encoding="utf-8") as f:
        plantilla = f.read()
        
    try:
        puntos = json.loads(puntos_debiles_json)
    except Exception:
        puntos = []

    # Verificación de tipo para evitar iterar caracteres si no viene como lista
    if not isinstance(puntos, list):
        puntos = [str(puntos)] if puntos else []
        
    puntos_str = ""
    for p in puntos:
        puntos_str += f"• {p}\n"

    # Formateo defensivo: solo minusculizamos el primer carácter para proteger nombres propios
    propuesta_limpia = propuesta.strip() if propuesta else ""
    if propuesta_limpia and propuesta_limpia[0].isupper():
        propuesta_limpia = propuesta_limpia[0].lower() + propuesta_limpia[1:]

    cuerpo = plantilla.format(
        nombre_empresa=nombre_empresa,
        puntos_debiles=puntos_str,
        propuesta_mejora=propuesta_limpia,
        agencia_nombre=AGENCIA_NOMBRE,
        remitente_nombre=REMITENTE_NOMBRE,
        remitente_cargo=REMITENTE_CARGO
    )
    return cuerpo

def enviar_correos_pendientes():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT id, url, nombre_empresa, email, puntos_debiles, propuesta_mejora 
        FROM leads 
        WHERE estado = 'calificado' 
          AND email IS NOT NULL 
          AND email != 'NA' 
          AND email != ''
    """)
    leads = cursor.fetchall()
    
    if not leads:
        print("📨 No hay leads calificados con email listos para enviar en este momento.")
        conn.close()
        return

    print(f"🚀 Preparando el envío de {len(leads)} correos...")

    for index, lead in enumerate(leads):
        lead_id, url, nombre, email_destino, puntos, propuesta = lead
        
        print(f"📧 Redactando correo para: {nombre} ({email_destino})")
        
        try:
            # Conexión SMTP individual por lead para evitar timeouts en pausas largas
            with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
                server.starttls()
                server.login(EMAIL_EMISOR, EMAIL_PASSWORD)
                
                msg = MIMEMultipart()
                msg['From'] = EMAIL_EMISOR
                msg['To'] = email_destino
                
                asunto_base = random.choice(ASUNTOS_VARIADOS)
                msg['Subject'] = asunto_base.format(nombre=nombre)
                
                cuerpo = generar_cuerpo_correo(nombre, puntos, propuesta)
                msg.attach(MIMEText(cuerpo, 'plain'))
                
                server.send_message(msg)
            
            cursor.execute("UPDATE leads SET estado = 'enviado' WHERE id = ?", (lead_id,))
            conn.commit()
            print(f"✈️ ¡Correo enviado con éxito a {nombre}!")
            
            if index < len(leads) - 1:
                tiempo_espera = random.randint(15, 45)
                print(f"⏳ Esperando {tiempo_espera} segundos antes del siguiente envío...")
                time.sleep(tiempo_espera)

        except Exception as e:
            print(f"❌ Error al enviar correo a {nombre} ({email_destino}): {e}")
            continue

    conn.close()
    print("\n🏁 Tanda de correos finalizada.")

if __name__ == "__main__":
    enviar_correos_pendientes()