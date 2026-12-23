import re
from calendar import monthrange
from datetime import date

from dateutil.relativedelta import relativedelta

from src import config as cfg
from src.privacy import ocultar_datos_personales
from src.schemas import (
    ClinicalCriteria,
    ClinicalNote,
    CriterionResult,
    CriterionStatus,
)


MESES = {
    "enero": 1,
    "febrero": 2,
    "marzo": 3,
    "abril": 4,
    "mayo": 5,
    "junio": 6,
    "julio": 7,
    "agosto": 8,
    "septiembre": 9,
    "octubre": 10,
    "noviembre": 11,
    "diciembre": 12,
}

FECHA = r"(?:(?P<mes>[a-z]+) de )?(?P<anio>\d{4})\b"
INICIO = r"(?:^|[.;]\s*|:\s*)"


def _resultado(
    valor: bool | None,
    evidencia: str | None = None,
) -> CriterionResult:
    if valor is None:
        return CriterionResult(
            estado=CriterionStatus.SIN_INFO,
            evidencia=evidencia,
        )

    estado = (
        CriterionStatus.CUMPLE
        if valor
        else CriterionStatus.NO_CUMPLE
    )

    return CriterionResult(
        estado=estado,
        evidencia=evidencia,
    )


def _fecha_anterior(
    coincidencia: re.Match,
    corte: date,
    inclusivo: bool,
) -> bool | None:
    anio = int(coincidencia["anio"])
    nombre_mes = coincidencia["mes"]
    mes = MESES.get((nombre_mes or "").lower())

    if not anio or (nombre_mes and not mes):
        return None

    inicio = date(anio, mes or 1, 1)
    mes_final = mes or 12

    fin = date(
        anio,
        mes_final,
        monthrange(anio, mes_final)[1],
    )

    if inicio > cfg.REFERENCE_DATE:
        return None

    if fin < corte or (inclusivo and fin == corte):
        return True

    if inicio > corte or (not inclusivo and inicio == corte):
        return False

    return None


def _extraer_diagnostico(texto: str) -> CriterionResult:
    patron = (
        INICIO
        + r"(?P<cita>(?:diabetes (?:mellitus )?tipo |DM\s*)"
        r"(?P<tipo>1|2|II|I)\b"
        r"(?: (?:diagnosticada en|desde) "
        + FECHA
        + r")?)"
    )

    hallazgos = list(
        re.finditer(patron, texto, re.IGNORECASE)
    )

    if len(hallazgos) != 1:
        return _resultado(None)

    coincidencia = hallazgos[0]
    evidencia = coincidencia["cita"]

    if coincidencia["tipo"].upper() in {"1", "I"}:
        return _resultado(False, evidencia)

    if not coincidencia["anio"]:
        return _resultado(None, evidencia)

    corte = cfg.REFERENCE_DATE - relativedelta(
        years=cfg.MIN_DIAGNOSIS_YEARS
    )

    cumple = _fecha_anterior(
        coincidencia,
        corte,
        inclusivo=True,
    )

    return _resultado(cumple, evidencia)


def _extraer_otro_estudio(texto: str) -> CriterionResult:
    patron = (
        INICIO
        + r"(?P<cita>No participa en otros estudios clínicos|"
        r"Participa actualmente en el estudio\b|"
        r"Participó en un estudio que terminó en "
        + FECHA
        + r")"
    )

    hallazgos = list(
        re.finditer(patron, texto, re.IGNORECASE)
    )

    if len(hallazgos) != 1:
        return _resultado(None)

    coincidencia = hallazgos[0]
    evidencia = coincidencia["cita"]

    if not coincidencia["anio"]:
        participa = not evidencia.lower().startswith("no ")
        return _resultado(participa, evidencia)

    corte = cfg.REFERENCE_DATE - relativedelta(
        months=cfg.OTHER_STUDY_MONTHS
    )

    antiguo = _fecha_anterior(
        coincidencia,
        corte,
        inclusivo=False,
    )

    if antiguo is None:
        return _resultado(None, evidencia)

    return _resultado(not antiguo, evidencia)


def _extraer_binario(
    texto: str,
    positivo: str,
    negativo: str,
) -> CriterionResult:
    afirmacion = re.search(
        positivo,
        texto,
        re.IGNORECASE,
    )

    negacion = re.search(
        negativo,
        texto,
        re.IGNORECASE,
    )

    if bool(afirmacion) == bool(negacion):
        return _resultado(None)

    coincidencia = afirmacion or negacion

    return _resultado(
        bool(afirmacion),
        coincidencia["cita"],
    )


def _extraer_medicion(
    texto: str,
    patron: str,
    evaluar,
) -> CriterionResult:
    hallazgos = list(
        re.finditer(patron, texto, re.IGNORECASE)
    )

    if len(hallazgos) != 1:
        return _resultado(None)

    coincidencia = hallazgos[0]

    valor = float(
        coincidencia[1].replace(",", ".")
    )

    return _resultado(
        evaluar(valor),
        coincidencia[0],
    )


def extraer_criterios(
    nota: ClinicalNote,
) -> ClinicalCriteria:
    texto = ocultar_datos_personales(nota.texto)

    edades = list(
        re.finditer(
            r"\bpaciente (?:hombre |mujer )?de (\d{1,3}) años\b",
            texto,
            re.IGNORECASE,
        )
    )

    coincidencia_edad = (
        edades[0] if len(edades) == 1 else None
    )

    edad = (
        int(coincidencia_edad[1])
        if coincidencia_edad
        else None
    )

    if coincidencia_edad:
        criterio_edad = _resultado(
            cfg.MIN_AGE <= edad <= cfg.MAX_AGE,
            coincidencia_edad[0],
        )
    else:
        criterio_edad = _resultado(None)

    if (
        nota.sexo_biologico_codigo == 1
        or (
            edad is not None
            and edad > cfg.PREGNANCY_MAX_AGE
        )
    ):
        embarazo = CriterionResult(
            estado=CriterionStatus.NO_APLICA,
            evidencia=(
                coincidencia_edad[0]
                if coincidencia_edad
                else None
            ),
        )
    else:
        embarazo = _extraer_binario(
            texto,
            INICIO
            + r"(?P<cita>Cursa embarazo de \d+ semanas)",
            r"(?P<cita>Test de embarazo negativo)",
        )

    criterios = ClinicalCriteria(
        edad=criterio_edad,

        diagnostico=_extraer_diagnostico(texto),

        hba1c=_extraer_medicion(
            texto,
            r"\b(?:HbA1c|hemoglobina glicosilada)"
            r"\s*:?\s*(\d+(?:[.,]\d+)?)(?:\s*%)?",
            lambda valor: (
                cfg.MIN_HBA1C <= valor <= cfg.MAX_HBA1C
            ),
        ),

        embarazo=embarazo,

        renal=_extraer_medicion(
            texto,
            r"\bVFG(?: estimada)?\s*:?\s*"
            r"(\d+(?:[.,]\d+)?)\s*mL/min",
            lambda valor: valor < cfg.SEVERE_RENAL_THRESHOLD,
        ),

        insulina=_extraer_binario(
            texto,
            r"(?:^|[.;,:]\s*)"
            r"(?P<cita>usa insulina\b|"
            r"insulina (?:NPH|glargina) \d+ UI\b)",
            r"\b(?P<cita>no usa insulina|sin insulina)\b",
        ),

        otro_estudio=_extraer_otro_estudio(texto),
    )

    for nombre, criterio in criterios:
        if (
            criterio.evidencia
            and criterio.evidencia not in nota.texto
        ):
            raise ValueError(
                f"Evidencia no verificable para {nombre}."
            )

    return criterios