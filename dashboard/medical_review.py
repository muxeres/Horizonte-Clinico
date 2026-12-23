import pandas as pd
import streamlit as st

from sqlalchemy.exc import SQLAlchemyError

from src.database import (
    obtener_estado,
    obtener_estados,
    obtener_historial,
    registrar_decision,
)
from src.notifications import generar_aviso
from src.schemas import ReviewStatus, ScreeningResult


ESTADOS_REVISION = {
    "pendiente": "Pendiente",
    "visto": "Visto",
    "aceptado": "Aceptado para evaluación",
    "descartado": "Descartado",
}


RESULTADOS = {
    "candidato": "Posible candidato",
    "no_candidato": "No candidato",
    "revisar": "Requiere revisión",
}


CRITERIOS = {
    "edad": "Edad",
    "diagnostico": "Diagnóstico y antigüedad",
    "hba1c": "HbA1c",
    "embarazo": "Embarazo",
    "renal": "Insuficiencia renal grave",
    "insulina": "Uso de insulina",
    "otro_estudio": "Otro estudio clínico",
}


ESTADOS_CRITERIOS = {
    "cumple": "Cumple",
    "no_cumple": "No cumple",
    "sin_info": "Sin información",
    "no_aplica": "No aplica",
}


INCLUSIONES = (
    "edad",
    "diagnostico",
    "hba1c",
)


EXCLUSIONES = (
    "embarazo",
    "renal",
    "insulina",
    "otro_estudio",
)


def guardar_decision(
    resultado: ScreeningResult,
    estado: ReviewStatus,
) -> None:
    try:
        registrar_decision(
            nota_id=resultado.nota_id,
            paciente_id=resultado.paciente_id,
            medico_id=resultado.medico_id,
            estado=estado,
        )

    except ValueError as error:
        st.warning(str(error))
        return

    except SQLAlchemyError:
        st.error(
            "No fue posible guardar la decisión médica. "
            "Verifique la conexión con la base de datos."
        )
        return

    st.session_state["mensaje_revision"] = (
        "Decisión médica registrada correctamente."
    )

    st.rerun()


def mostrar_clasificacion(
    resultado: ScreeningResult,
) -> None:
    clasificacion = resultado.resultado.value

    if clasificacion == "candidato":
        st.success(
            "Posible candidato para evaluación médica."
        )

    elif clasificacion == "revisar":
        st.warning(
            "Se requiere información adicional "
            "para determinar la elegibilidad."
        )

    else:
        st.error(
            "El paciente no cumple las condiciones "
            "de preselección."
        )


def construir_tabla_criterios(
    resultado: ScreeningResult,
    campos: tuple[str, ...],
) -> pd.DataFrame:
    registros = []

    for campo in campos:
        criterio = getattr(
            resultado.criterios,
            campo,
        )

        registros.append(
            {
                "Criterio": CRITERIOS[campo],
                "Estado": ESTADOS_CRITERIOS[
                    criterio.estado.value
                ],
                "Evidencia textual": (
                    criterio.evidencia
                    or "Sin evidencia disponible"
                ),
            }
        )

    return pd.DataFrame(registros)


def mostrar_criterios(
    resultado: ScreeningResult,
) -> None:
    st.markdown("#### Criterios de inclusión")

    inclusiones = construir_tabla_criterios(
        resultado,
        INCLUSIONES,
    )

    st.dataframe(
        inclusiones,
        hide_index=True,
        width="stretch",
        column_config={
            "Criterio": st.column_config.TextColumn(
                width="medium",
            ),
            "Estado": st.column_config.TextColumn(
                width="small",
            ),
            "Evidencia textual": st.column_config.TextColumn(
                width="large",
            ),
        },
    )

    st.markdown("#### Criterios de exclusión")

    st.caption(
        "El estado «Cumple» indica que la condición "
        "de exclusión está presente."
    )

    exclusiones = construir_tabla_criterios(
        resultado,
        EXCLUSIONES,
    )

    st.dataframe(
        exclusiones,
        hide_index=True,
        width="stretch",
        column_config={
            "Criterio": st.column_config.TextColumn(
                width="medium",
            ),
            "Estado": st.column_config.TextColumn(
                width="small",
            ),
            "Evidencia textual": st.column_config.TextColumn(
                width="large",
            ),
        },
    )

    faltantes = [
        CRITERIOS[nombre]
        for nombre, criterio in resultado.criterios
        if criterio.estado.value == "sin_info"
    ]

    if faltantes:
        st.warning(
            "Información pendiente de verificación: "
            + ", ".join(faltantes)
            + "."
        )


def mostrar_indicadores(
    asignados: list[ScreeningResult],
    estados: dict[str, str],
) -> None:
    conteos = {
        estado: sum(
            estados.get(
                resultado.nota_id,
                "pendiente",
            ) == estado
            for resultado in asignados
        )
        for estado in ESTADOS_REVISION
    }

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

    total = len(asignados)

    finalizados = (
        conteos["aceptado"]
        + conteos["descartado"]
    )

    progreso = (
        finalizados / total
        if total
        else 0.0
    )

    st.progress(
        progreso,
        text=(
            f"Avance de revisión: {progreso:.1%} · "
            f"{finalizados} de {total} decisiones"
        ),
    )


def mostrar_historial(
    medico: str,
) -> None:
    st.subheader("Historial de decisiones")

    try:
        historial = [
            registro
            for registro in obtener_historial()
            if registro["medico_id"] == medico
        ]

    except SQLAlchemyError:
        st.error(
            "No fue posible recuperar el historial."
        )
        return

    if not historial:
        st.info(
            "No existen decisiones registradas "
            "para este médico."
        )
        return

    registros = pd.DataFrame(
        [
            {
                "Fecha y hora UTC": registro[
                    "fecha"
                ].strftime("%d/%m/%Y %H:%M:%S"),
                "Paciente": registro["paciente_id"],
                "Nota": registro["nota_id"],
                "Médico": registro["medico_id"],
                "Estado": ESTADOS_REVISION.get(
                    registro["estado"],
                    registro["estado"],
                ),
            }
            for registro in historial
        ]
    )

    st.dataframe(
        registros,
        hide_index=True,
        width="stretch",
    )

    st.download_button(
        label="Exportar historial",
        data=registros.to_csv(
            index=False
        ).encode("utf-8-sig"),
        file_name=f"revisiones_{medico}.csv",
        mime="text/csv",
        key=f"exportar_historial_{medico}",
    )


def mostrar_acciones(
    resultado: ScreeningResult,
    estado: str,
) -> None:
    st.subheader("Decisión médica")

    if estado == ReviewStatus.PENDIENTE.value:
        if st.button(
            "Registrar como visto",
            type="primary",
            key=f"visto_{resultado.nota_id}",
            width="stretch",
        ):
            guardar_decision(
                resultado,
                ReviewStatus.VISTO,
            )

    elif estado == ReviewStatus.VISTO.value:
        izquierda, derecha = st.columns(2)

        if izquierda.button(
            "Aceptar para evaluación",
            type="primary",
            key=f"aceptar_{resultado.nota_id}",
            width="stretch",
        ):
            guardar_decision(
                resultado,
                ReviewStatus.ACEPTADO,
            )

        if derecha.button(
            "Descartar",
            key=f"descartar_{resultado.nota_id}",
            width="stretch",
        ):
            guardar_decision(
                resultado,
                ReviewStatus.DESCARTADO,
            )

    elif estado == ReviewStatus.ACEPTADO.value:
        st.success(
            "Caso aceptado para evaluación médica."
        )

    elif estado == ReviewStatus.DESCARTADO.value:
        st.warning(
            "Caso descartado por el médico tratante."
        )


def mostrar_detalle(
    resultado: ScreeningResult,
) -> None:
    try:
        estado = obtener_estado(
            resultado.nota_id
        )

    except SQLAlchemyError:
        st.error(
            "No fue posible consultar el estado "
            "de la revisión."
        )
        return

    aviso = generar_aviso(resultado)

    st.divider()

    st.subheader("Detalle del aviso")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Paciente",
        resultado.paciente_id,
    )

    c2.metric(
        "Médico",
        resultado.medico_id,
    )

    c3.metric(
        "Nota clínica",
        resultado.nota_id,
    )

    mostrar_clasificacion(resultado)

    st.markdown("#### Aviso al médico")

    st.info(aviso.mensaje)

    st.caption(
        f"Extensión del aviso: "
        f"{len(aviso.mensaje.split())}/60 palabras."
    )

    st.write(
        "**Estado actual:**",
        ESTADOS_REVISION.get(
            estado,
            estado,
        ),
    )

    with st.expander(
        "Consultar criterios y evidencias",
        expanded=True,
    ):
        mostrar_criterios(resultado)

    mostrar_acciones(
        resultado,
        estado,
    )


def mostrar_revisiones(
    resultados: list[ScreeningResult],
) -> None:
    st.title("Revisión médica")

    st.caption(
        "Gestión de avisos de preselección "
        "y seguimiento de decisiones clínicas."
    )

    mensaje = st.session_state.pop(
        "mensaje_revision",
        None,
    )

    if mensaje:
        st.success(mensaje)

    candidatos = [
        resultado
        for resultado in resultados
        if resultado.resultado.value
        in {"candidato", "revisar"}
    ]

    if not candidatos:
        st.info(
            "No existen avisos disponibles para revisión."
        )
        return

    try:
        estados = obtener_estados()

    except SQLAlchemyError:
        st.error(
            "No fue posible recuperar las decisiones "
            "registradas."
        )
        return

    medicos = sorted(
        {
            resultado.medico_id
            for resultado in candidatos
        }
    )

    c1, c2 = st.columns(2)

    medico = c1.selectbox(
        "Médico tratante",
        medicos,
        key="revision_medico",
    )

    filtro = c2.selectbox(
        "Estado de revisión",
        ["Todos"] + list(ESTADOS_REVISION.values()),
        key="revision_estado",
    )

    asignados = [
        resultado
        for resultado in candidatos
        if resultado.medico_id == medico
    ]

    mostrar_indicadores(
        asignados,
        estados,
    )

    st.divider()

    filtrados = [
        resultado
        for resultado in asignados
        if filtro == "Todos"
        or ESTADOS_REVISION.get(
            estados.get(
                resultado.nota_id,
                "pendiente",
            )
        ) == filtro
    ]

    st.subheader("Bandeja de avisos")

    if not filtrados:
        st.info(
            "No existen avisos para los filtros "
            "seleccionados."
        )

    else:
        tabla = pd.DataFrame(
            [
                {
                    "Paciente": resultado.paciente_id,
                    "Nota": resultado.nota_id,
                    "Clasificación": RESULTADOS[
                        resultado.resultado.value
                    ],
                    "Estado": ESTADOS_REVISION.get(
                        estados.get(
                            resultado.nota_id,
                            "pendiente",
                        ),
                        "Pendiente",
                    ),
                }
                for resultado in filtrados
            ]
        )

        st.dataframe(
            tabla,
            hide_index=True,
            width="stretch",
        )

        opciones = {
            f"{resultado.paciente_id} · "
            f"{resultado.nota_id}": resultado
            for resultado in filtrados
        }

        seleccion = st.selectbox(
            "Seleccionar paciente",
            list(opciones),
            key="aviso_seleccionado",
        )

        resultado = opciones[seleccion]

        mostrar_detalle(resultado)

    st.divider()

    mostrar_historial(medico)

    st.caption(
        "La decisión definitiva corresponde al médico "
        "tratante y al equipo científico del estudio."
    )
