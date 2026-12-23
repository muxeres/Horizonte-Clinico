import json

import pandas as pd
import plotly.express as px
import streamlit as st

from dashboard.overview import aplicar_estilo_grafico
from src.config import RESULTS_DIR


COLORES_MODELOS = {
    "Horizonte Clínico": "#682070",
    "Palabras clave": "#347DD6",
}


ESCALA_MORADA = [
    "#FAF6FC",
    "#EADDEF",
    "#C49ACC",
    "#9653A1",
    "#682070",
    "#1D0B30",
]


def cargar_metricas():
    ruta = RESULTS_DIR / "metricas.json"

    with ruta.open(
        "r",
        encoding="utf-8",
    ) as archivo:
        return json.load(archivo)


def mostrar_matriz(nombre, titulo):
    matriz = pd.read_csv(
        RESULTS_DIR / nombre,
        index_col=0,
        encoding="utf-8-sig",
    )

    etiquetas = {
        "candidato": "Candidato",
        "no_candidato": "No candidato",
        "revisar": "Revisar",
    }

    matriz = matriz.rename(
        index=etiquetas,
        columns=etiquetas,
    )

    figura = px.imshow(
        matriz,
        text_auto=True,
        color_continuous_scale=ESCALA_MORADA,
        aspect="auto",
        zmin=0,
        labels={
            "x": "Predicción",
            "y": "Referencia",
            "color": "Casos",
        },
        title=titulo,
    )

    aplicar_estilo_grafico(figura)

    figura.update_layout(
        height=365,
        margin=dict(
            t=65,
            b=60,
            l=30,
            r=25,
        ),
        title_font=dict(
            family="Montserrat",
            color="#682070",
            size=16,
        ),
        coloraxis_showscale=False,
    )

    figura.update_traces(
        textfont=dict(size=17),
    )

    st.plotly_chart(
        figura,
        width="stretch",
        theme=None,
        config={"displayModeBar": False},
    )


def mostrar_rendimiento():
    st.title("Rendimiento del asistente")

    st.caption(
        "Evaluación comparativa sobre el conjunto "
        "de notas clínicas etiquetadas."
    )

    archivos = [
        "metricas.json",
        "matriz_asistente.csv",
        "matriz_baseline.csv",
        "metricas_criterios.csv",
        "comparacion.csv",
    ]

    faltantes = [
        archivo
        for archivo in archivos
        if not (RESULTS_DIR / archivo).is_file()
    ]

    if faltantes:
        st.warning(
            "Los resultados de evaluación "
            "no están disponibles."
        )

        st.code(
            "python -m evaluation.evaluate",
            language="bash",
        )
        return

    metricas = cargar_metricas()

    asistente = metricas["asistente"]
    baseline = metricas["baseline"]

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Exactitud",
        f"{asistente['accuracy']:.2%}",
    )

    c2.metric(
        "F1 macro",
        f"{asistente['f1_macro']:.2%}",
    )

    c3.metric(
        "Descartes incorrectos",
        asistente["descartes_incorrectos"],
    )

    c4.metric(
        "Notas etiquetadas",
        asistente["total"],
    )

    if asistente["cumple_ca1"]:
        st.success(
            "Ningún candidato de referencia fue "
            "descartado incorrectamente."
        )
    else:
        st.error(
            "Se identificaron descartes incorrectos."
        )

    st.divider()

    st.subheader("Comparación de resultados")

    indicadores = {
        "accuracy": "Exactitud",
        "precision_macro": "Precisión macro",
        "recall_macro": "Sensibilidad macro",
        "f1_macro": "F1 macro",
    }

    registros = []

    for clave, nombre in indicadores.items():
        for modelo, valores in (
            ("Horizonte Clínico", asistente),
            ("Palabras clave", baseline),
        ):
            registros.append(
                {
                    "Métrica": nombre,
                    "Modelo": modelo,
                    "Resultado": valores[clave],
                }
            )

    comparativa = pd.DataFrame(registros)

    figura = px.bar(
        comparativa,
        x="Métrica",
        y="Resultado",
        color="Modelo",
        barmode="group",
        text_auto=".1%",
        color_discrete_map=COLORES_MODELOS,
    )

    figura.update_traces(
        textposition="outside",
        cliponaxis=False,
    )

    figura.update_yaxes(
        range=[0, 1.15],
        tickformat=".0%",
        gridcolor="#EDE5F0",
        title_text=None,
    )

    figura.update_xaxes(
        title_text=None,
    )

    aplicar_estilo_grafico(figura)

    st.plotly_chart(
        figura,
        width="stretch",
        theme=None,
        config={"displayModeBar": False},
    )

    st.caption(
        "F1 macro asigna el mismo peso a cada clase "
        "de elegibilidad, independientemente de su frecuencia."
    )

    st.divider()

    st.subheader("Matrices de confusión")

    izquierda, derecha = st.columns(2)

    with izquierda:
        mostrar_matriz(
            "matriz_asistente.csv",
            "Horizonte Clínico",
        )

    with derecha:
        mostrar_matriz(
            "matriz_baseline.csv",
            "Clasificador por palabras clave",
        )

    st.divider()

    st.subheader("Evaluación por criterio")

    criterios = pd.read_csv(
        RESULTS_DIR / "metricas_criterios.csv",
        encoding="utf-8-sig",
    )

    criterios = criterios.rename(
        columns={
            "criterio": "Criterio",
            "total": "Evaluados",
            "aciertos": "Aciertos",
            "errores": "Errores",
            "accuracy": "Exactitud",
        }
    )

    nombres = {
        "edad": "Edad",
        "diagnostico": "Diagnóstico",
        "hba1c": "HbA1c",
        "embarazo": "Embarazo",
        "renal": "Función renal",
        "insulina": "Insulina",
        "otro_estudio": "Otro estudio clínico",
    }

    criterios["Criterio"] = criterios[
        "Criterio"
    ].replace(nombres)

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Criterios evaluados",
        int(criterios["Evaluados"].sum()),
    )

    c2.metric(
        "Aciertos",
        int(criterios["Aciertos"].sum()),
    )

    c3.metric(
        "Errores",
        int(criterios["Errores"].sum()),
    )

    tabla_criterios = criterios.copy()

    tabla_criterios["Exactitud"] = tabla_criterios[
        "Exactitud"
    ].map(lambda valor: f"{valor:.2%}")

    st.dataframe(
        tabla_criterios,
        hide_index=True,
        width="stretch",
    )

    st.divider()

    st.subheader("Eficiencia computacional")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Procesamiento de 60 notas",
        f"{asistente['tiempo_total_60_notas']:.3f} s",
    )

    c2.metric(
        "Tiempo medio por nota",
        f"{asistente['tiempo_total_60_notas'] / 60 * 1000:.2f} ms",
    )

    c3.metric(
        "Costo API por nota",
        f"USD {asistente['costo_api_por_nota_usd']:.2f}",
    )

    st.divider()

    st.subheader("Análisis de discrepancias")

    comparacion = pd.read_csv(
        RESULTS_DIR / "comparacion.csv",
        encoding="utf-8-sig",
    )

    errores_asistente = (
        comparacion["esperado"]
        != comparacion["asistente"]
    )

    errores_baseline = (
        comparacion["esperado"]
        != comparacion["baseline"]
    )

    c1, c2 = st.columns(2)

    c1.metric(
        "Errores del asistente",
        int(errores_asistente.sum()),
    )

    c2.metric(
        "Errores del baseline",
        int(errores_baseline.sum()),
    )

    filtro = st.radio(
        "Visualización",
        [
            "Discrepancias",
            "Todos los resultados",
        ],
        horizontal=True,
    )

    if filtro == "Discrepancias":
        tabla = comparacion[
            errores_asistente | errores_baseline
        ].copy()
    else:
        tabla = comparacion.copy()

    tabla = tabla[
        [
            "nota_id",
            "esperado",
            "asistente",
            "baseline",
        ]
    ].rename(
        columns={
            "nota_id": "Nota",
            "esperado": "Referencia",
            "asistente": "Horizonte Clínico",
            "baseline": "Palabras clave",
        }
    )

    st.dataframe(
        tabla,
        hide_index=True,
        width="stretch",
    )

    st.download_button(
        label="Exportar resultados de evaluación",
        data=comparacion.to_csv(
            index=False
        ).encode("utf-8-sig"),
        file_name="evaluacion_horizonte_clinico.csv",
        mime="text/csv",
        key="exportar_evaluacion",
    )

    st.warning(
        "Los resultados corresponden al conjunto ficticio "
        "utilizado durante el desarrollo. La capacidad de "
        "generalización requiere una evaluación independiente."
    )