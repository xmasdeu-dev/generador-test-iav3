import streamlit as st
import PyPDF2
import io
from groq import Groq
from dotenv import load_dotenv
import os

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

st.set_page_config(page_title="Generador de Test", page_icon="📄")
st.title("📄 Generador de Preguntas tipo Test")
st.write("Sube un PDF y la IA generará un cuestionario automáticamente.")

def extraer_texto_pdf(archivo):
    try:
        reader = PyPDF2.PdfReader(archivo)
        texto = ""
        for pagina in reader.pages:
            texto += pagina.extract_text() or ""
        if not texto.strip():
            return None, "El PDF parece estar vacío o es una imagen escaneada."
        texto_limpio = texto.encode("utf-8", errors="ignore").decode("utf-8")
        return texto_limpio, None
    except Exception as e:
        return None, f"Error al leer el PDF: {str(e)}"

def generar_test(texto, num_preguntas):
    prompt = f"""Eres un asistente académico experto. A partir del siguiente texto, genera {num_preguntas} preguntas tipo test con 4 opciones cada una (A, B, C, D) e indica cuál es la respuesta correcta.

Formato de respuesta:
1. [Pregunta]
A) ...
B) ...
C) ...
D) ...
Respuesta correcta: [letra]

Texto:
{texto[:4000]}"""

    try:
        respuesta = client.chat.completions.create(
model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "Eres un asistente académico experto en crear cuestionarios educativos."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=2000
        )
        return respuesta.choices[0].message.content, None
    except Exception as e:
        return None, f"Error al conectar con la IA: {str(e)}"

# --- Interfaz ---
archivo = st.file_uploader("Sube tu PDF aquí", type=["pdf"])
num_preguntas = st.slider("¿Cuántas preguntas quieres?", min_value=3, max_value=15, value=5)

if archivo:
    st.info("PDF cargado correctamente. Haz clic en el botón para generar el test.")

    if st.button("🧠 Generar Test"):
        with st.spinner("Extrayendo texto del PDF..."):
            texto, error = extraer_texto_pdf(archivo)

        if error:
            st.error(error)
        else:
            st.success(f"Texto extraído correctamente ({len(texto)} caracteres).")
            with st.spinner("Generando preguntas con IA..."):
                test, error = generar_test(texto, num_preguntas)

            if error:
                st.error(error)
            else:
                st.markdown("---")
                st.subheader("📝 Tu Test")
                st.markdown(test)
