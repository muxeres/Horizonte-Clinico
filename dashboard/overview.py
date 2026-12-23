import pandas as pd
import plotly.express as px
import streamlit as st

from src.config import REFERENCE_DATE, STUDY_ID
from src.database import obtener_estados
from src.pipeline import resumir_resultados


COLORES = {
    "Posible candidato": "#347DD6",
    "No candidato": "#682070",
    "Revisar": "#B7791F",
}


ETIQUETAS = {
    "candidato": "Posible candidato",
    "no_candidato": "No candidato",
    "revisar": "Revisar",
}


def aplicar_estilo_grafico(figura):
    figura.update_layout(
        font=dict(
            family="Montserrat, sans-serif",
            size=12,
            color="#333333",
        ),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        height=370,
        margin=dict(
            t=25,
            b=65,
            l=25,
            r=25,
        ),
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.15,
            xanchor="center",
            x=0.5,
            title_text="",
        ),
        hoverlabel=dict(
            bgcolor="#FFFFFF",
            font_family="Montserrat, sans-serif",
            font_color="#333333",
        ),
    )

    return figura


def mostrar_resumen(resultados):
    st.title("Resumen ejecutivo")

    st.caption(
        f"Estudio {STUDY_ID} · "
        f"Fecha de referencia "
        f"{REFERENCE_DATE.strftime('%d/%m/%Y')}"
    )

    if not resultados:
        st.info("No existen registros disponibles.")
        return

    resumen = resumir_resultados(resultados)

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Notas evaluadas",
        resumen["total"],
    )

    c2.metric(
        "Posibles candidatos",
        resumen["candidato"],
    )

    c3.metric(
        "Revisión requerida",
        resumen["revisar"],
    )

    c4.metric(
        "No candidatos",
        resumen["no_candidato"],
    )

    st.divider()

    datos = pd.DataFrame(
        [
            {
                "Paciente": resultado.paciente_id,
                "Médico": resultado.medico_id,
                "Resultado": ETIQUETAS[
                    resultado.resultado.value
                ],
            }
            for resultado in resultados
        ]
    )

    izquierda, derecha = st.columns(2)

    with izquierda:
        st.subheader("Distribución de elegibilidad")

        distribucion = (
            datos.groupby("Resultado")
            .size()
            .reset_index(name="Cantidad")
        )

        figura = px.pie(
            distribucion,
            names="Resultado",
            values="Cantidad",
            color="Resultado",
            color_discrete_map=COLORES,
            hole=0.65,
        )

        aplicar_estilo_grafico(figura)

        figura.update_traces(
            textinfo="percent+value",
            textposition="outside",
            automargin=True,
            textfont=dict(
                family="Montserrat, sans-serif",
                size=12,
                color="#333333",
            ),
            marker=dict(
                line=dict(
                    color="#FFFFFF",
                    width=3,
                )
            ),
            hovertemplate=(
                "%{label}<br>"
                "Pacientes: %{value}<br>"
                "Porcentaje: %{percent}"
                "<extra></extra>"
            ),
        )

        figura.add_annotation(
            text=f"<b>{resumen['total']}</b><br>Notas",
            x=0.5,
            y=0.5,
            xref="paper",
            yref="paper",
            showarrow=False,
            font=dict(
                family="Montserrat, sans-serif",
                size=20,
                color="#682070",
            ),
        )

        figura.update_layout(
            height=390,
            margin=dict(
                t=35,
                b=85,
                l=45,
                r=45,
            ),
            legend=dict(
                orientation="h",
                yanchor="top",
                y=-0.12,
                xanchor="center",
                x=0.5,
                font=dict(size=11),
            ),
        )

        st.plotly_chart(
            figura,
            width="stretch",
            theme=None,
            config={"displayModeBar": False},
            key="distribucion_elegibilidad",
        )

    with derecha:
        st.subheader("Distribución por médico")

        agrupado = (
            datos.groupby(
                ["Médico", "Resultado"]
            )
            .size()
            .reset_index(name="Cantidad")
        )

        figura = px.bar(
            agrupado,
            x="Médico",
            y="Cantidad",
            color="Resultado",
            color_discrete_map=COLORES,
            text="Cantidad",
            barmode="stack",
        )

        aplicar_estilo_grafico(figura)

        figura.update_traces(
            textposition="inside",
            textfont=dict(
                family="Montserrat, sans-serif",
                color="#FFFFFF",
                size=12,
            ),
            hovertemplate=(
                "Médico: %{x}<br>"
                "Pacientes: %{y}"
                "<extra>%{fullData.name}</extra>"
            ),
        )

        figura.update_yaxes(
            gridcolor="#EDE5F0",
            title_text="Pacientes",
            rangemode="tozero",
            automargin=True,
        )

        figura.update_xaxes(
            title_text=None,
            automargin=True,
            tickangle=0,
            tickfont=dict(
                family="Montserrat, sans-serif",
                size=11,
            ),
        )

        figura.update_layout(
            height=390,
            margin=dict(
                t=25,
                b=90,
                l=65,
                r=25,
            ),
            bargap=0.30,
            legend=dict(
                orientation="h",
                yanchor="top",
                y=-0.18,
                xanchor="center",
                x=0.5,
                font=dict(size=11),
            ),
        )

        st.plotly_chart(
            figura,
            width="stretch",
            theme=None,
            config={"displayModeBar": False},
            key="distribucion_medicos",
        )

    st.divider()

    st.subheader("Seguimiento de avisos médicos")

    estados = obtener_estados()

    avisos = [
        resultado
        for resultado in resultados
        if resultado.resultado.value
        in {"candidato", "revisar"}
    ]

    conteos = {
        "pendiente": 0,
        "visto": 0,
        "aceptado": 0,
        "descartado": 0,
    }

    for resultado in avisos:
        estado = estados.get(
            resultado.nota_id,
            "pendiente",
        )

        conteos[estado] += 1

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Pendientes",
        conteos["pendiente"],
    )

    c2.metric(
        "Vistos",
        conteos["visto"],
    )

    c3.metric(
        "Aceptados",
        conteos["aceptado"],
    )

    c4.metric(
        "Descartados",
        conteos["descartado"],
    )

    total = len(avisos)

    atendidos = (
        conteos["aceptado"]
        + conteos["descartado"]
    )

    progreso = atendidos / total if total else 0.0

    st.progress(
        progreso,
        text=(
            f"Avance de revisión médica: "
            f"{progreso:.1%} · "
            f"{atendidos} de {total} decisiones"
        ),
    )

    st.divider()

    st.subheader("Información clínica pendiente")

    st.caption(
        "Cantidad de pacientes con información "
        "insuficiente para verificar cada criterio."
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

    pendientes = []

    for campo, nombre in nombres.items():
        cantidad = sum(
            getattr(
                resultado.criterios,
                campo,
            ).estado.value == "sin_info"
            for resultado in resultados
        )

        pendientes.append(
            {
                "Criterio": nombre,
                "Sin información": cantidad,
            }
        )

    tabla = pd.DataFrame(pendientes)

    tabla = tabla.sort_values(
        by="Sin información",
        ascending=True,
    )

    valor_maximo = max(
        1,
        int(tabla["Sin información"].max()),
    )

    figura = px.bar(
        tabla,
        x="Sin información",
        y="Criterio",
        orientation="h",
        text="Sin información",
        color_discrete_sequence=["#682070"],
    )

    aplicar_estilo_grafico(figura)

    figura.update_traces(
        textposition="outside",
        cliponaxis=False,
        textfont=dict(
            family="Montserrat, sans-serif",
            size=13,
            color="#682070",
        ),
        marker=dict(
            color="#682070",
        ),
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Pacientes sin información: %{x}"
            "<extra></extra>"
        ),
    )

    figura.update_xaxes(
        title_text="Cantidad de pacientes",
        title_font=dict(
            family="Montserrat, sans-serif",
            size=13,
            color="#333333",
        ),
        gridcolor="#EDE5F0",
        zeroline=False,
        dtick=max(1, valor_maximo // 10),
        automargin=True,
        range=[
            0,
            valor_maximo * 1.25,
        ],
        tickfont=dict(
            family="Montserrat, sans-serif",
            size=12,
            color="#333333",
        ),
    )

    figura.update_yaxes(
        title_text=None,
        categoryorder="total ascending",
        automargin=True,
        ticklabelposition="outside",
        showgrid=False,
        tickfont=dict(
            family="Montserrat, sans-serif",
            size=13,
            color="#333333",
        ),
    )

    figura.update_layout(
        height=420,
        margin=dict(
            l=190,
            r=65,
            t=20,
            b=65,
        ),
        showlegend=False,
        bargap=0.35,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
    )

    st.plotly_chart(
        figura,
        width="stretch",
        theme=None,
        config={"displayModeBar": False},
        key="informacion_clinica_pendiente",
    )

    st.divider()

    st.caption(
        "Información obtenida exclusivamente del conjunto "
        "de datos ficticios del estudio EST-01. "
        "La elegibilidad definitiva requiere evaluación médica."
    )