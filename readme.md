# Auditoría Express & Outreach Bot - PixelWeb

Este proyecto es un sistema de automatización inteligente diseñado para la prospección de clientes de desarrollo web y optimización de conversión (CRO). El bot es capaz de escanear una lista de sitios web, analizarlos utilizando Inteligencia Artificial para detectar debilidades técnicas o visuales, almacenar la información de forma local y redactar/enviar correos fríos hiper-personalizados de manera automatizada.

---

## ¿Por qué se hizo este proyecto?

En el sector de las agencias de desarrollo, la prospección en frío manual consume demasiado tiempo. Este sistema se creó para:
1. **Automatizar el análisis:** Identificar de forma automática los puntos de dolor de un cliente potencial (mal diseño, textos confusos, falta de llamados a la acción).
2. **Personalización masiva:** Evitar los correos genéricos que van directo a spam. Cada correo enviado incluye argumentos técnicos reales extraídos directamente de la web del lead.
3. **Persistencia y Control:** Mantener un registro claro de qué webs han sido auditadas, cuáles están calificadas y a quiénes ya se les envió un correo, evitando duplicar impactos.
4. **Arquitectura Modular:** Separar el motor de lógica de envío del contenido del mensaje mediante plantillas externas, facilitando el mantenimiento y la reutilización del código.

---

## 🛠️ Stack Tecnológico Utilizado

* 🐍 **Python 3.14+** | Lenguaje principal y núcleo del ecosistema de automatización.
* 🕸️ **[ScrapeGraphAI](https://github.com/ScrapeGraphAI/Scrapegraph-ai)** | Framework de raspado de datos de código abierto basado en gráficos de ejecución, utilizado para descargar, limpiar y pre-procesar el HTML de las páginas web de forma eficiente.
* 🤖 **Google Gemini 2.5 Flash (vía API)** | El motor de Inteligencia Artificial encargado de razonar como un desarrollador senior y estructurar las auditorías estrictamente en formato JSON.
* 🗄️ **SQLite** | Base de datos relacional ultra-ligera integrada localmente (`auditorias.db`), utilizada para el control riguroso de los estados del pipeline (pendiente, calificado, enviado).
* ✉️ **SMTPlib (Nativo)** | Librería oficial de Python empleada para gestionar la conexión segura y la salida de los correos electrónicos automatizados.

---

## 📦 Instalación y Configuración en otra PC

Si quieres clonar este proyecto y ejecutarlo en una máquina totalmente limpia, sigue estos pasos:

### 1. Clonar el repositorio y preparar el entorno
Abre tu terminal en la carpeta del proyecto y crea un entorno virtual de Python para aislar las dependencias:

```bash
# Crear el entorno virtual
python -m venv venv

# Activar el entorno virtual
# En Windows (CMD/PowerShell):
.\venv\Scripts\activate
# En Linux/Mac:
source venv/bin/activate
```

### 2. Instalar las dependencias necesarias
Con el entorno virtual activo, instala las librerías requeridas ejecutando:
```bash
pip install scrapegraphai python-dotenv
```
**(Nota: ScrapeGraphAI instalará de forma automática las dependencias de control del navegador y conectores necesarios para su funcionamiento).**

### 3. Configurar las variables de entorno (.env)
Crea un archivo llamado .env en la raíz del proyecto y configura tus credenciales y datos corporativos:
  **En main.py: Inserta tu API Key de Google Gemini en la configuración del gráfico:**
```env
GEMINI_API_KEY=tu_api_key_de_gemini_aqui
EMAIL_EMISOR=tu_correo_de_agencia@gmail.com
EMAIL_PASSWORD=tu_contraseña_de_aplicacion_de_16_letras

# Configuración de marca
AGENCIA_NOMBRE=Tú_nombre_de_la_agencia
REMITENTE_NOMBRE=Tú_nombre
REMITENTE_CARGO=Cargo_del_remitente
```

## 4. Configurar la plantilla de correo
Asegúrate de tener el archivo plantilla_correo.txt en la raíz del proyecto con el cuerpo del mensaje en texto plano, utilizando las etiquetas dinámicas {nombre_empresa}, {puntos_debiles}, {propuesta_mejora}, {agencia_nombre}, {remitente_nombre} y {remitente_cargo} para que el script las reemplace automáticamente.

---

## Modo de Uso
El sistema funciona en dos fases independientes para garantizar un control absoluto antes del envío de correos:

**Fase 1: Extracción y Auditoría con IA**
Alimenta la lista urls_a_probar dentro de main.py con los sitios web que deseas analizar y ejecuta:
```bash
python main.py
```
Esto inicializará la base de datos, registrará los leads, llamará a Gemini para auditarlos y guardará los resultados (puntos débiles, propuesta de mejora y datos de contacto) cambiando el estado del lead a calificado

**Fase 2: Envío del Outreach Automatizado**
Una vez que hayas verificado tus leads en la base de datos (puedes usar extensiones como SQLite Viewer), ejecuta el módulo de correo:
```bash
python emails.py
```
El script leerá el archivo plantilla_correo.txt, seleccionará un asunto de forma aleatoria, montará la estructura personalizada para cada negocio reemplazando las etiquetas, enviará el correo respetando un delay aleatorio de seguridad humana para evitar los filtros de spam y marcará el lead como enviado.
---