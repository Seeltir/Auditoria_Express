import sqlite3
import json

DB_NAME = "auditorias.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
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
            estado TEXT DEFAULT 'pendiente', -- pendiente, calificado, descartado, enviado
            fecha_registro DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    conn.commit()
    conn.close()
    print("💾 Base de datos inicializada correctamente.")

def guardar_auditoria(url, datos_ia):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    try:
        if isinstance(datos_ia, str):
            try:
                datos_ia = json.loads(datos_ia)
            except:
                datos_ia = {}
        
        if not isinstance(datos_ia, dict):
            datos_ia = {}

        if "content" in datos_ia:
            content = datos_ia["content"]
        else:
            content = datos_ia

        if not isinstance(content, dict):
            content = {}

        nombre = content.get("nombre_empresa", "Desconocido")
        contacto = content.get("contacto", {})
        
        if isinstance(contacto, dict):
            email = contacto.get("email", "NA")
            telefono = contacto.get("telefono", "NA")
        else:
            email = "NA"
            telefono = "NA"
        
        puntos_lista = content.get("puntos_debiles", [])
        puntos_json = json.dumps(puntos_lista if isinstance(puntos_lista, list) else [])
        propuesta = content.get("propuesta_mejora", "Sin propuesta generada")
        
        estado = "calificado" if puntos_lista else "descartado"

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
    finally:
        conn.close()

if __name__ == "__main__":
    init_db()