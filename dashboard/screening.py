import pandas as pd
import streamlit as st

from src.config import DIAGNOSIS_CODE
from src.eligibility import (
    EXCLUSIONES,
    INCLUSIONES,
)
from src.notifications import generar_aviso


NOMBRES = {
    "edad": "Edad",
    "diagnostico": "Diagnóstico y antigüedad",
    "hba1c": "HbA1c",
    "embarazo": "Embarazo",
    "renal": "Insuficiencia renal grave",
    "insulina": "Uso de insulina",
    "otro_estudio": "Otro estudio clínico",
}


ESTADOS = {
    "cumple": "Cumple",
    "no_cumple": "No cumple",
    "sin_info": "Sin información",
    "no_aplica": "No aplica",
}


RESULTADOS = {
    "candidato": "Posible candidato",
    "no_candidato": "No candidato",
    "revisar": "Requiere revisión",
}


def mostrar_clasificacion(resultado):
    estado = resultado.resultado.value

    if estado == "candidato":
        st.success(
            "Posible candidato para evaluación médica."
        )

    elif estado == "revisar":
        st.warning(
            "Información insuficiente. "
            "Se requiere revisión médica."
        )

    else:
        st.error(
            "No cumple las condiciones "
            "de preselección del estudio."
        )


def construir_tabla(criterios, campos):
    registros = []

    for nombre in campos:
        criterio = getattr(criterios, nombre)

        registros.append(
            {
                "Criterio": NOMBRES[nombre],
                "Estado": ESTADOS[
                    criterio.estado.value
                ],
                "Evidencia textual": (
                    criterio.evidencia
                    or "Sin evidencia disponible"
                ),
            }
        )

    return pd.DataFrame(registros)


def mostrar_tabla_criterios(tabla):
    st.dataframe(
        tabla,
        hide_index=True,
        width="stretch",
        column_config={
            "Criterio": st.column_config.TextColumn(
                "Criterio",
                width="medium",
            ),
            "Estado": st.column_config.TextColumn(
                "Estado",
                width="small",
            ),
            "Evidencia textual": st.column_config.TextColumn(
                "Evidencia textual",
                width="large",
            ),
        },
    )


def mostrar_criterios(resultado):
    st.subheader("Criterios de inclusión")

    inclusiones = construir_tabla(
        resultado.criterios,
        INCLUSIONES,
    )

    mostrar_tabla_criterios(inclusiones)

    st.subheader("Criterios de exclusión")

    st.caption(
        "En los criterios de exclusión, "
        "«Cumple» indica la presencia de una "
        "condición excluyente."
    )

    exclusiones = construir_tabla(
        resultado.criterios,
        EXCLUSIONES,
    )

    mostrar_tabla_criterios(exclusiones)

    faltantes = [
        NOMBRES[nombre]
        for nombre, criterio in resultado.criterios
        if criterio.estado.value == "sin_info"
    ]

    if faltantes:
        st.warning(
            "Información pendiente de verificación: "
            + ", ".join(faltantes)
        )


def mostrar_evaluacion(resultados):
    st.title("Evaluación clínica")

    st.caption(
        f"Estudio EST-01 · Diabetes mellitus tipo 2 · "
        f"CIE-10 {DIAGNOSIS_CODE}"
    )

    if not resultados:
        st.info("No existen registros disponibles.")
        return

    medicos = sorted(
        {resultado.medico_id for resultado in resultados}
    )

    c1, c2, c3 = st.columns(3)

    medico = c1.selectbox(
        "Médico tratante",
        ["Todos"] + medicos,
        key="screening_medico",
    )

    clasificacion = c2.selectbox(
        "Clasificación",
        ["Todas"] + list(RESULTADOS.values()),
        key="screening_resultado",
    )

    filtrados = [
        resultado
        for resultado in resultados
        if (
            medico == "Todos"
            or resultado.medico_id == medico
        )
        and (
            clasificacion == "Todas"
            or RESULTADOS[resultado.resultado.value]
            == clasificacion
        )
    ]

    if not filtrados:
        st.info(
            "No existen registros para los "
            "filtros seleccionados."
        )
        return

    opciones = {
        f"{r.paciente_id} · {r.nota_id}": r
        for r in filtrados
    }

    seleccion = c3.selectbox(
        "Paciente",
        list(opciones),
        key="screening_paciente",
    )

    resultado = opciones[seleccion]

    st.caption(
        f"{len(filtrados)} registros disponibles."
    )

    st.divider()

    c1, c2, c3 = st.columns(3)

    c1.metric("Paciente", resultado.paciente_id)
    c2.metric("Médico", resultado.medico_id)
    c3.metric("Nota clínica", resultado.nota_id)

    mostrar_clasificacion(resultado)

    criterios = resultado.criterios

    inclusiones_cumplidas = sum(
        getattr(
            criterios,
            campo,
        ).estado.value == "cumple"
        for campo in INCLUSIONES
    )

    exclusiones_presentes = sum(
        getattr(
            criterios,
            campo,
        ).estado.value == "cumple"
        for campo in EXCLUSIONES
    )

    pendientes = sum(
        criterio.estado.value == "sin_info"
        for _, criterio in criterios
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Inclusiones cumplidas",
        f"{inclusiones_cumplidas}/{len(INCLUSIONES)}",
    )

    c2.metric(
        "Exclusiones presentes",
        exclusiones_presentes,
    )

    c3.metric(
        "Datos pendientes",
        pendientes,
    )

    st.divider()

    mostrar_criterios(resultado)

    st.divider()

    aviso = generar_aviso(resultado)

    st.subheader("Resumen para el médico")

    st.info(aviso.mensaje)

    st.caption(
        f"Extensión del aviso: "
        f"{len(aviso.mensaje.split())}/60 palabras."
    )

    st.divider()

    st.subheader("Resultados de preselección")

    tabla = pd.DataFrame(
        [
            {
                "Paciente": r.paciente_id,
                "Nota": r.nota_id,
                "Médico": r.medico_id,
                "Clasificación": RESULTADOS[
                    r.resultado.value
                ],
            }
            for r in filtrados
        ]
    )

    st.dataframe(
        tabla,
        hide_index=True,
        width="stretch",
    )

    st.download_button(
        label="Exportar resultados filtrados",
        data=tabla.to_csv(
            index=False
        ).encode("utf-8-sig"),
        file_name="preseleccion_clinica.csv",
        mime="text/csv",
        key="exportar_preseleccion",
    )