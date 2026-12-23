import pandas as pd
import streamlit as st

from dashboard.screening import (
    RESULTADOS,
    mostrar_clasificacion,
    mostrar_criterios,
)
from src.database import (
    obtener_estado,
    obtener_estados,
    obtener_historial,
    registrar_decision,
)
from src.notifications import generar_aviso
from src.schemas import ReviewStatus


ESTADOS_REVISION = {
    "pendiente": "Pendiente",
    "visto": "Visto",
    "aceptado": "Aceptado para evaluación",
    "descartado": "Descartado",
}


def guardar_decision(resultado, estado):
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

    except Exception:
        st.error(
            "No fue posible registrar la decisión médica."
        )
        return

    st.session_state["mensaje_revision"] = (
        "Decisión médica registrada correctamente."
    )

    st.rerun()


def mostrar_historial(medico):
    st.subheader("Historial de decisiones")

    historial = [
        registro
        for registro in obtener_historial()
        if registro["medico_id"] == medico
    ]

    if not historial:
        st.info(
            "No existen decisiones registradas "
            "para este médico."
        )
        return

    registros = pd.DataFrame(
        [
            {
                "Fecha y hora UTC": registro["fecha"].strftime(
                    "%d/%m/%Y %H:%M:%S"
                ),
                "Paciente": registro["paciente_id"],
                "Nota": registro["nota_id"],
                "Médico": registro["medico_id"],
                "Decisión": ESTADOS_REVISION[
                    registro["estado"]
                ],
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
        key="exportar_historial",
    )


def mostrar_revisiones(resultados):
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
        if resultado.resultado.value in {
            "candidato",
            "revisar",
        }
    ]

    if not candidatos:
        st.info("No existen avisos disponibles.")
        return

    estados = obtener_estados()

    medicos = sorted(
        {resultado.medico_id for resultado in candidatos}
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

    c1.metric("Pendientes", conteos["pendiente"])
    c2.metric("Vistos", conteos["visto"])
    c3.metric("Aceptados", conteos["aceptado"])
    c4.metric("Descartados", conteos["descartado"])

    st.divider()

    filtrados = [
        resultado
        for resultado in asignados
        if filtro == "Todos"
        or ESTADOS_REVISION[
            estados.get(
                resultado.nota_id,
                "pendiente",
            )
        ] == filtro
    ]

    st.subheader("Bandeja de avisos")

    if not filtrados:
        st.info(
            "No existen avisos con los filtros seleccionados."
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
                    "Estado": ESTADOS_REVISION[
                        estados.get(
                            resultado.nota_id,
                            "pendiente",
                        )
                    ],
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
            f"{r.paciente_id} · {r.nota_id}": r
            for r in filtrados
        }

        seleccion = st.selectbox(
            "Seleccionar paciente",
            list(opciones),
            key="aviso_seleccionado",
        )

        resultado = opciones[seleccion]

        estado = obtener_estado(
            resultado.nota_id
        )

        aviso = generar_aviso(resultado)

        st.divider()

        st.subheader("Detalle del aviso")

        mostrar_clasificacion(resultado)

        st.info(aviso.mensaje)

        st.write(
            "**Estado actual:**",
            ESTADOS_REVISION[estado],
        )

        with st.expander(
            "Consultar criterios y evidencias",
            expanded=True,
        ):
            mostrar_criterios(resultado)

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

    st.divider()

    mostrar_historial(medico)

    st.caption(
        "La decisión final corresponde al médico tratante "
        "y al equipo científico del estudio."
    )