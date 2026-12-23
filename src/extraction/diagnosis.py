from dataclasses import dataclass

import regex as re

from src import config as cfg
from src.extraction import patterns as p
from src.extraction.context import (
    TipoContexto,
    clasificar_contexto,
    obtener_clausula,
)
from src.extraction.temporal import (
    IntervaloTemporal,
    evaluar_antiguedad_diagnostico,
    extraer_intervalo,
)
from src.schemas import CriterionResult, CriterionStatus


@dataclass(frozen=True, slots=True)
class DiagnosticoClinico:
    codigo: str
    evidencia: str
    contexto: TipoContexto
    intervalo: IntervaloTemporal | None


FECHA_DIAGNOSTICO = re.compile(
    r"\b(?:"
    r"diagnosticad[oa]\s+(?:en|el|desde)"
    r"|diagn[oó]stico\s+(?:en|el|desde)"
    r"|desde(?:\s+el)?"
    r"|debut[oó]?\s+(?:en|el)"
    r")\s+"
    r"(?P<fecha>"
    r"\d{4}-\d{1,2}-\d{1,2}"
    r"|\d{1,2}[/-]\d{1,2}[/-]\d{4}"
    rf"|(?:\d{{1,2}}\s+de\s+)?{p.MES_TEXTO}"
    r"\s+(?:de\s+)?\d{4}"
    r"|(?:19|20)\d{2}"
    r")\b",
    re.IGNORECASE,
)


DURACION_DIAGNOSTICO = re.compile(
    rf"\b(?:"
    rf"hace\s+{p.CANTIDAD}\s+"
    r"(?:años?|mes(?:es)?|semanas?|d[ií]as?)"
    rf"|{p.CANTIDAD}\s+"
    r"(?:años?|mes(?:es)?|semanas?|d[ií]as?)"
    r"\s+de\s+(?:evoluci[oó]n|diagn[oó]stico)"
    r")\b",
    re.IGNORECASE,
)


def extraer_fecha_diagnostico(
    evidencia: str,
) -> IntervaloTemporal | None:
    intervalos = []

    for patron in (
        FECHA_DIAGNOSTICO,
        DURACION_DIAGNOSTICO,
    ):
        for coincidencia in patron.finditer(evidencia):
            intervalo = extraer_intervalo(
                coincidencia.group()
            )

            if intervalo is None:
                return None

            intervalos.append(intervalo)

    if not intervalos:
        return None

    inicio = max(
        intervalo.inicio for intervalo in intervalos
    )

    fin = min(
        intervalo.fin for intervalo in intervalos
    )

    if inicio > fin:
        return None

    return IntervaloTemporal(
        inicio=inicio,
        fin=fin,
        evidencia=evidencia,
    )


def identificar_diagnosticos(
    texto: str,
) -> list[DiagnosticoClinico]:
    diagnosticos = []

    patrones = (
        (p.DIABETES_TIPO_2, cfg.DIAGNOSIS_CODE),
        (p.DIABETES_TIPO_1, "E10"),
    )

    for patron, codigo in patrones:
        for coincidencia in patron.finditer(texto):
            evidencia = obtener_clausula(
                texto,
                coincidencia.start(),
                coincidencia.end(),
            )

            contexto = clasificar_contexto(
                evidencia
            )

            intervalo = extraer_fecha_diagnostico(
                evidencia
            )

            diagnosticos.append(
                DiagnosticoClinico(
                    codigo=codigo,
                    evidencia=evidencia,
                    contexto=contexto,
                    intervalo=intervalo,
                )
            )

    return diagnosticos


def extraer_diagnostico(
    texto: str,
) -> CriterionResult:
    diagnosticos = identificar_diagnosticos(texto)

    relevantes = [
        diagnostico
        for diagnostico in diagnosticos
        if diagnostico.contexto != TipoContexto.FAMILIAR
    ]

    if not relevantes:
        return CriterionResult(
            estado=CriterionStatus.SIN_INFO
        )

    tipo_2 = [
        diagnostico
        for diagnostico in relevantes
        if diagnostico.codigo == cfg.DIAGNOSIS_CODE
    ]

    tipo_1_confirmado = [
        diagnostico
        for diagnostico in relevantes
        if diagnostico.codigo == "E10"
        and diagnostico.contexto == TipoContexto.AFIRMADO
    ]

    confirmados = [
        diagnostico
        for diagnostico in tipo_2
        if diagnostico.contexto == TipoContexto.AFIRMADO
    ]

    negados = [
        diagnostico
        for diagnostico in tipo_2
        if diagnostico.contexto == TipoContexto.NEGADO
    ]

    inciertos = [
        diagnostico
        for diagnostico in tipo_2
        if diagnostico.contexto in {
            TipoContexto.INCIERTO,
            TipoContexto.FUTURO,
            TipoContexto.CONTRADICTORIO,
        }
    ]

    if confirmados and (
        negados or tipo_1_confirmado or inciertos
    ):
        return CriterionResult(
            estado=CriterionStatus.SIN_INFO
        )

    if inciertos:
        return CriterionResult(
            estado=CriterionStatus.SIN_INFO,
            evidencia=inciertos[0].evidencia,
        )

    if not confirmados:
        if negados:
            return CriterionResult(
                estado=CriterionStatus.NO_CUMPLE,
                evidencia=negados[0].evidencia,
            )

        if tipo_1_confirmado and not tipo_2:
            return CriterionResult(
                estado=CriterionStatus.NO_CUMPLE,
                evidencia=tipo_1_confirmado[0].evidencia,
            )

        return CriterionResult(
            estado=CriterionStatus.SIN_INFO
        )

    con_fecha = [
        diagnostico
        for diagnostico in confirmados
        if diagnostico.intervalo is not None
    ]

    if not con_fecha:
        return CriterionResult(
            estado=CriterionStatus.SIN_INFO,
            evidencia=confirmados[0].evidencia,
        )

    inicio = max(
        diagnostico.intervalo.inicio
        for diagnostico in con_fecha
    )

    fin = min(
        diagnostico.intervalo.fin
        for diagnostico in con_fecha
    )

    if inicio > fin:
        return CriterionResult(
            estado=CriterionStatus.SIN_INFO
        )

    seleccionado = min(
        con_fecha,
        key=lambda diagnostico: (
            diagnostico.intervalo.fin
            - diagnostico.intervalo.inicio
        ),
    )

    estado = evaluar_antiguedad_diagnostico(
        seleccionado.intervalo
    )

    return CriterionResult(
        estado=estado,
        evidencia=seleccionado.evidencia,
    )