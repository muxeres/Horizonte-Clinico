from src import config as cfg
from src.extraction import patterns as p
from src.extraction.context import (
    TipoContexto,
    extraer_menciones,
    resolver_contexto,
)
from src.extraction.numeric import extraer_vfg
from src.extraction.temporal import (
    evaluar_participacion_reciente,
    extraer_intervalo,
)
from src.schemas import CriterionResult, CriterionStatus


def sin_informacion() -> CriterionResult:
    return CriterionResult(
        estado=CriterionStatus.SIN_INFO
    )


def evaluar_menciones(
    texto: str,
    patron,
) -> CriterionResult:
    menciones = extraer_menciones(texto, patron)
    contexto = resolver_contexto(menciones)

    estados = {
        TipoContexto.AFIRMADO: CriterionStatus.CUMPLE,
        TipoContexto.NEGADO: CriterionStatus.NO_CUMPLE,
    }

    if contexto not in estados:
        return sin_informacion()

    evidencia = next(
        mencion.evidencia
        for mencion in menciones
        if mencion.contexto == contexto
    )

    return CriterionResult(
        estado=estados[contexto],
        evidencia=evidencia,
    )


def extraer_embarazo(
    texto: str,
    sexo_biologico_codigo: int,
    edad: int | None,
    evidencia_edad: str | None = None,
) -> CriterionResult:
    if (
        sexo_biologico_codigo == 1
        or (
            edad is not None
            and edad > cfg.PREGNANCY_MAX_AGE
        )
    ):
        return CriterionResult(
            estado=CriterionStatus.NO_APLICA,
            evidencia=evidencia_edad,
        )

    return evaluar_menciones(
        texto,
        p.EMBARAZO,
    )


def extraer_insulina(texto: str) -> CriterionResult:
    return evaluar_menciones(
        texto,
        p.INSULINA,
    )


def extraer_renal(texto: str) -> CriterionResult:
    return extraer_vfg(texto)


def extraer_otro_estudio(
    texto: str,
) -> CriterionResult:
    menciones = extraer_menciones(
        texto,
        p.ESTUDIO_CLINICO,
    )

    resultados = []

    for mencion in menciones:
        evidencia = mencion.evidencia
        contexto = mencion.contexto

        if contexto in {
            TipoContexto.FAMILIAR,
            TipoContexto.FUTURO,
        }:
            continue

        if contexto == TipoContexto.NEGADO:
            estado = CriterionStatus.NO_CUMPLE

        elif contexto == TipoContexto.PASADO:
            intervalo = extraer_intervalo(evidencia)

            estado = evaluar_participacion_reciente(
                intervalo
            )

        elif (
            contexto == TipoContexto.AFIRMADO
            and p.PARTICIPACION.search(evidencia)
        ):
            estado = CriterionStatus.CUMPLE

        else:
            estado = CriterionStatus.SIN_INFO

        resultados.append(
            CriterionResult(
                estado=estado,
                evidencia=evidencia,
            )
        )

    if not resultados:
        return sin_informacion()

    estados = {
        resultado.estado
        for resultado in resultados
    }

    if len(estados) > 1:
        return sin_informacion()

    return resultados[0]