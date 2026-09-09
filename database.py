import sqlite3
import json

DB_NAME = "auditorias.db"

def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS leads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT UNIQUE NOT NULL,
                nombre_empresa TEXT,
                email TEXT,
                telefono TEXT,
                puntos_debiles TEXT, -- Guardaremos la lista como un string JSON
                propuesta_mejora TEXT,
                estado TEXT DEFAULT 'pendiente', -- pendiente, calificado, descartado, enviado, error
                fecha_registro DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
    print("💾 Base de datos inicializada correctamente.")

def guardar_auditoria(url, datos_ia):
    try:
        # 1. Parseo inicial si llega como string
        if isinstance(datos_ia, str):
            try:
                datos_ia = json.loads(datos_ia)
            except Exception:
                datos_ia = {}
        
        if not isinstance(datos_ia, dict):
            datos_ia = {}

        # 2. Extracción de la clave 'content' si viene envuelta
        content = datos_ia.get("content") if "content" in datos_ia else datos_ia
        if not isinstance(content, dict):
            content = {}

        # 3. Saneamiento de campos con fallback seguro ante valores null/None
        nombre = content.get("nombre_empresa") or "Desconocido"
        contacto = content.get("contacto") if isinstance(content.get("contacto"), dict) else {}
        
        # Email: Limpieza de espacios, minúsculas y normalización de nulos
        email_raw = contacto.get("email")
        if email_raw and isinstance(email_raw, str) and email_raw.strip().lower() not in ["na", "none", "null", ""]:
            email = email_raw.strip().lower()
        else:
            email = "NA"

        # Teléfono
        telefono_raw = contacto.get("telefono")
        telefono = telefono_raw.strip() if telefono_raw and isinstance(telefono_raw, str) else "NA"

        # Puntos débiles y propuesta
        puntos_lista = content.get("puntos_debiles")
        if not isinstance(puntos_lista, list):
            puntos_lista = []

        # ensure_ascii=False conserva tildes y eñes legibles en la BD
        puntos_json = json.dumps(puntos_lista, ensure_ascii=False)
        propuesta = content.get("propuesta_mejora") or "Sin propuesta generada"
        
        # Clasificación del lead
        estado = "calificado" if puntos_lista else "descartado"

        # 4. Guardar/Actualizar en SQLite
        with sqlite3.connect(DB_NAME) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO leads (url, nombre_empresa, email, telefono, puntos_debiles, propuesta_mejora, estado)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(url) DO UPDATE SET
                    nombre_empresa=excluded.nombre_empresa,
                    email=excluded.email,
                    telefono=excluded.telefono,
                    puntos_debiles=excluded.puntos_debiles,
                    propuesta_mejora=excluded.propuesta_mejora,
                    estado=excluded.estado
            """, (url, nombre, email, telefono, puntos_json, propuesta, estado))
            conn.commit()
            
        print(f"✅ Lead guardado/actualizado en BD: {nombre} ({estado})")
        
    except Exception as e:
        print(f"❌ Error interno al procesar/guardar en BD: {e}")

if __name__ == "__main__":
    init_db()