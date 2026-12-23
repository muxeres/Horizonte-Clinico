from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

import regex as re

from src import config as cfg
from src.extraction import patterns as p
from src.schemas import CriterionResult, CriterionStatus


@dataclass(frozen=True, slots=True)
class MedicionNumerica:
    valor: Decimal
    unidad: str | None
    operador: str
    evidencia: str
    inicio: int
    fin: int


OPERADORES = {
    "=": "=",
    "<": "<",
    ">": ">",
    "<=": "<=",
    ">=": ">=",
    "≤": "<=",
    "≥": ">=",
    "menor que": "<",
    "menor de": "<",
    "mayor que": ">",
    "mayor de": ">",
    "inferior a": "<",
    "superior a": ">",
    "igual a": "=",
}


def convertir_decimal(
    valor: str,
) -> Decimal | None:
    valor = valor.strip().replace(",", ".")

    if not re.fullmatch(r"\d+(?:\.\d+)?", valor):
        return None

    try:
        numero = Decimal(valor)

        if not numero.is_finite():
            return None

        return numero

    except InvalidOperation:
        return None


def normalizar_operador(
    operador: str | None,
) -> str | None:
    if not operador:
        return "="

    operador = " ".join(
        operador.lower().split()
    )

    return OPERADORES.get(operador)


def normalizar_unidad(
    unidad: str | None,
) -> str | None:
    if not unidad:
        return None

    return (
        unidad.lower()
        .replace(" ", "")
        .replace(",", ".")
        .replace("²", "2")
    )


def extraer_mediciones(
    texto: str,
    patron: re.Pattern,
) -> list[MedicionNumerica]:
    mediciones = []

    for coincidencia in patron.finditer(texto):
        grupos = coincidencia.groupdict()

        valor = convertir_decimal(
            grupos["valor"]
        )

        operador = normalizar_operador(
            grupos.get("operador")
        )

        if valor is None or operador is None:
            continue

        mediciones.append(
            MedicionNumerica(
                valor=valor,
                unidad=normalizar_unidad(
                    grupos.get("unidad")
                ),
                operador=operador,
                evidencia=coincidencia.group(),
                inicio=coincidencia.start(),
                fin=coincidencia.end(),
            )
        )

    return mediciones


def seleccionar_medicion(
    mediciones: list[MedicionNumerica],
) -> MedicionNumerica | None:
    if not mediciones:
        return None

    valores = {
        (
            medicion.valor,
            medicion.unidad,
            medicion.operador,
        )
        for medicion in mediciones
    }

    if len(valores) != 1:
        return None

    return mediciones[0]


def construir_resultado(
    cumple: bool | None,
    evidencia: str | None = None,
) -> CriterionResult:
    if cumple is None:
        estado = CriterionStatus.SIN_INFO

    elif cumple:
        estado = CriterionStatus.CUMPLE

    else:
        estado = CriterionStatus.NO_CUMPLE

    return CriterionResult(
        estado=estado,
        evidencia=evidencia,
    )


def evaluar_rango(
    medicion: MedicionNumerica,
    minimo: Decimal,
    maximo: Decimal,
) -> bool | None:
    valor = medicion.valor
    operador = medicion.operador

    if operador == "=":
        return minimo <= valor <= maximo

    if operador == "<" and valor <= minimo:
        return False

    if operador == "<=" and valor < minimo:
        return False

    if operador == ">" and valor >= maximo:
        return False

    if operador == ">=" and valor > maximo:
        return False

    return None


def evaluar_inferior(
    medicion: MedicionNumerica,
    limite: Decimal,
) -> bool | None:
    valor = medicion.valor
    operador = medicion.operador

    if operador == "=":
        return valor < limite

    if operador == "<":
        return True if valor <= limite else None

    if operador == "<=":
        return True if valor < limite else None

    if operador == ">":
        return False if valor >= limite else None

    if operador == ">=":
        return False if valor >= limite else None

    return None


def extraer_edad(texto: str) -> CriterionResult:
    patrones = (
        p.EDAD,
        p.EDAD_EXPLICITA,
        p.EDAD_EN_ANIOS,
    )

    edades = []

    for patron in patrones:
        for coincidencia in patron.finditer(texto):
            edad = int(coincidencia.group("edad"))

            edades.append(
                (edad, coincidencia.group())
            )

    if not edades:
        return construir_resultado(None)

    valores = {
        edad for edad, _ in edades
    }

    if len(valores) != 1:
        return construir_resultado(None)

    edad, evidencia = edades[0]

    return construir_resultado(
        cfg.MIN_AGE <= edad <= cfg.MAX_AGE,
        evidencia,
    )


def extraer_hba1c(texto: str) -> CriterionResult:
    mediciones = extraer_mediciones(
        texto,
        p.HBA1C_VALOR,
    )

    medicion = seleccionar_medicion(mediciones)

    if medicion is None:
        return construir_resultado(None)

    if medicion.unidad not in {None, "%"}:
        return construir_resultado(
            None,
            medicion.evidencia,
        )

    cumple = evaluar_rango(
        medicion,
        Decimal(str(cfg.MIN_HBA1C)),
        Decimal(str(cfg.MAX_HBA1C)),
    )

    return construir_resultado(
        cumple,
        medicion.evidencia,
    )


def extraer_vfg(texto: str) -> CriterionResult:
    mediciones = extraer_mediciones(
        texto,
        p.VFG_VALOR,
    )

    medicion = seleccionar_medicion(mediciones)

    if medicion is None:
        return construir_resultado(None)

    unidades_admitidas = {
        "ml/min",
    }

    if medicion.unidad not in unidades_admitidas:
        return construir_resultado(
            None,
            medicion.evidencia,
        )

    cumple_exclusion = evaluar_inferior(
        medicion,
        Decimal(str(cfg.SEVERE_RENAL_THRESHOLD)),
    )

    return construir_resultado(
        cumple_exclusion,
        medicion.evidencia,
    )