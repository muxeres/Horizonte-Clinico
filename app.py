import os
from pathlib import Path

import streamlit as st
import json

from src.schemas import ScreeningResult
from src.config import CLINICAL_NOTES_FILE
from dashboard.medical_review import mostrar_revisiones
from dashboard.overview import mostrar_resumen
from dashboard.performance import mostrar_rendimiento
from dashboard.screening import mostrar_evaluacion

from src.config import STUDY_ID
from src.database import inicializar_base_datos
from src.pipeline import procesar_notas


BASE_DIR = Path(__file__).resolve().parent
FAVICON = BASE_DIR / "assets" / "favicon.png"


st.set_page_config(
    page_title="Horizonte Clínico",
    page_icon=str(FAVICON) if FAVICON.is_file() else None,
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data(show_spinner=False)
def cargar_resultados():
    if CLINICAL_NOTES_FILE.is_file():
        return procesar_notas()

    archivo_demo = (
        BASE_DIR / "data" / "demo" / "resultados.json"
    )

    if not archivo_demo.is_file():
        raise FileNotFoundError(
            "No se encontraron datos de demostración."
        )

    with archivo_demo.open(
        "r",
        encoding="utf-8",
    ) as archivo:
        datos = json.load(archivo)

    return [
        ScreeningResult.model_validate(registro)
        for registro in datos
    ]


def aplicar_estilos():
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700;800&display=swap');

        :root {
            --morado: #682070;
            --morado-oscuro: #1D0B30;
            --violeta: #462064;
            --azul: #347DD6;
            --lavanda: #FAF6FC;
            --texto: #333333;
            --borde: #E5DBE8;
            --blanco: #FFFFFF;
        }

        .block-container {
            max-width: 1500px;
            padding-top: 3.5rem;
            padding-bottom: 3rem;
        }

        [data-testid="stAppViewContainer"] {
            background-color: var(--blanco);
        }

        [data-testid="stHeader"] {
            background-color: var(--blanco);
            border-top: 3px solid var(--azul);
        }

        [data-testid="stSidebar"] {
            background-color: var(--lavanda);
            border-right: 1px solid var(--borde);
        }

        [data-testid="stSidebar"] h1 {
            color: var(--morado);
            font-size: 1.55rem;
            font-weight: 800;
            letter-spacing: -0.6px;
        }

        h1, h2, h3, h4, h5, h6,
        p, label, button, input, textarea {
            font-family: 'Montserrat', sans-serif;
        }

        h1 {
            color: var(--morado-oscuro);
            font-size: 2rem;
            font-weight: 700;
            letter-spacing: -0.5px;
        }

        h2 {
            color: var(--morado);
            font-weight: 700;
        }

        h3 {
            color: var(--morado);
            font-size: 1.2rem;
            font-weight: 600;
        }

        [data-testid="stMetric"] {
            background-color: var(--blanco);
            border: 1px solid var(--borde);
            border-top: 3px solid var(--morado);
            border-radius: 8px;
            padding: 18px;
            min-height: 110px;
            box-shadow: 0 3px 12px rgba(29, 11, 48, 0.04);
        }

        [data-testid="stMetricValue"] {
            font-family: 'Montserrat', sans-serif;
            color: var(--morado);
            font-size: 2rem;
            font-weight: 700;
        }

        [data-testid="stMetricLabel"] p {
            color: var(--texto);
            font-size: 0.85rem;
            font-weight: 600;
        }

        [data-testid="stSidebar"] .stRadio label {
            padding: 7px 4px;
            font-weight: 500;
        }

        [data-testid="stSidebar"] .stRadio label:hover {
            color: var(--morado);
        }

        .stButton button,
        .stDownloadButton button {
            min-height: 42px;
            border-radius: 6px;
            font-weight: 600;
            transition: background-color 0.2s ease;
        }

        .stButton button[kind="primary"] {
            background-color: var(--morado);
            border: 1px solid var(--morado);
            color: var(--blanco);
        }

        .stButton button[kind="primary"]:hover {
            background-color: var(--violeta);
            border-color: var(--violeta);
        }

        .stButton button[kind="secondary"],
        .stDownloadButton button {
            background-color: var(--blanco);
            border: 1px solid var(--morado);
            color: var(--morado);
        }

        .stButton button[kind="secondary"]:hover,
        .stDownloadButton button:hover {
            background-color: var(--lavanda);
            border-color: var(--morado);
        }

        [data-testid="stDataFrame"] {
            border: 1px solid var(--borde);
            border-radius: 8px;
        }

        [data-testid="stExpander"] {
            border-color: var(--borde);
            border-radius: 8px;
        }

        [data-testid="stSelectbox"] label {
            font-weight: 600;
            color: var(--morado-oscuro);
        }

        [data-testid="stCaptionContainer"] p {
            font-size: 0.85rem;
            color: #62596A;
        }

        hr {
            border-color: var(--borde);
        }

        .encabezado-clinico {
            background: linear-gradient(
                115deg,
                #1D0B30 0%,
                #35154F 55%,
                #462064 100%
            );
            border-radius: 10px;
            padding: 28px 32px;
            margin-bottom: 24px;
            border-left: 5px solid var(--azul);
        }

        .encabezado-clinico h2 {
            font-family: 'Montserrat', sans-serif;
            color: #FFFFFF;
            font-size: 1.9rem;
            font-weight: 700;
            letter-spacing: -0.4px;
            padding: 0;
            margin: 0 0 8px 0;
        }

        .encabezado-clinico p {
            font-family: 'Montserrat', sans-serif;
            color: #EADDEF;
            font-size: 0.95rem;
            font-weight: 400;
            margin: 0;
        }

        .pie-clinico {
            font-family: 'Montserrat', sans-serif;
            font-size: 0.78rem;
            color: #62596A;
            text-align: center;
            margin-top: 30px;
            padding-top: 16px;
            border-top: 1px solid var(--borde);
        }

        @media (max-width: 768px) {
            .block-container {
                padding-left: 1rem;
                padding-right: 1rem;
            }

            .encabezado-clinico {
                padding: 20px;
            }

            .encabezado-clinico h2 {
                font-size: 1.4rem;
            }

            .encabezado-clinico p {
                font-size: 0.85rem;
            }

            [data-testid="stMetricValue"] {
                font-size: 1.6rem;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def mostrar_encabezado():
    st.markdown(
        """
        <div class="encabezado-clinico">
            <h2>Horizonte Clínico</h2>
            <p>
                Asistente de preselección de pacientes
                para estudios clínicos
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def mostrar_sidebar():
    with st.sidebar:
        if FAVICON.is_file():
            st.image(
                str(FAVICON),
                width=60,
            )

        st.title("Horizonte Clínico")

        st.caption(
            "Sistema de apoyo a la investigación clínica"
        )

        st.divider()

        pagina = st.radio(
            "Navegación",
            [
                "Resumen ejecutivo",
                "Evaluación clínica",
                "Revisión médica",
                "Rendimiento",
            ],
            key="navegacion_principal",
        )

        st.divider()

        st.markdown("**Estudio activo**")
        st.write(STUDY_ID)

        st.caption(
            "Diabetes mellitus tipo 2 · CIE-10 E11"
        )

        st.divider()

        st.markdown("**Entorno de demostración**")

        st.caption(
            "Los registros utilizados corresponden "
            "exclusivamente a datos ficticios."
        )

        if os.getenv("DATABASE_URL"):
            st.caption("Persistencia externa configurada.")
        else:
            st.caption("Persistencia local SQLite.")

        return pagina


def mostrar_pie():
    st.markdown(
        """
        <div class="pie-clinico">
            Horizonte Clínico · Estudio EST-01 ·
            La decisión final corresponde al médico tratante
            y al equipo científico.
        </div>
        """,
        unsafe_allow_html=True,
    )


def main():
    aplicar_estilos()

    mostrar_encabezado()

    pagina = mostrar_sidebar()

    if pagina == "Rendimiento":
        mostrar_rendimiento()
        mostrar_pie()
        return

    try:
        inicializar_base_datos()

    except Exception:
        st.error(
            "No se pudo inicializar la base de datos. "
            "Verifique la configuración de conexión."
        )
        st.stop()

    try:
        with st.spinner("Procesando notas clínicas..."):
            resultados = cargar_resultados()

    except FileNotFoundError:
        st.error(
            "No se encontraron los archivos de datos "
            "necesarios para ejecutar la aplicación."
        )
        st.stop()

    except Exception:
        st.error(
            "No fue posible completar el procesamiento "
            "de las notas clínicas."
        )
        st.stop()

    if pagina == "Resumen ejecutivo":
        mostrar_resumen(resultados)

    elif pagina == "Evaluación clínica":
        mostrar_evaluacion(resultados)

    elif pagina == "Revisión médica":
        mostrar_revisiones(resultados)

    mostrar_pie()


if __name__ == "__main__":
    main()