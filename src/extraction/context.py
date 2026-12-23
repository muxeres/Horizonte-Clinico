from dataclasses import dataclass
from enum import StrEnum

import regex as re

from src.extraction import patterns as p


class TipoContexto(StrEnum):
    AFIRMADO = "afirmado"
    NEGADO = "negado"
    INCIERTO = "incierto"
    FAMILIAR = "familiar"
    PASADO = "pasado"
    FUTURO = "futuro"
    CONTRADICTORIO = "contradictorio"
    SIN_INFORMACION = "sin_informacion"


@dataclass(frozen=True, slots=True)
class MencionClinica:
    termino: str
    evidencia: str
    contexto: TipoContexto
    inicio: int
    fin: int


LIMITE_CLAUSULA = re.compile(
    r"(?<!\d)\.(?=\s|$)"
    r"|(?<=\d)\.(?!\d)(?=\s|$)"
    r"|[;\n]+"
    r"|"
    + p.CONTRASTE.pattern,
    re.IGNORECASE,
)


NEGACION_ESPECIAL = re.compile(
    r"\b(?:"
    r"niega\s+uso\s+de"
    r"|no\s+utiliza"
    r"|no\s+recibe"
    r"|no\s+consume"
    r"|no\s+está\s+en\s+tratamiento\s+con"
    r"|sin\s+tratamiento\s+con"
    r"|ausencia\s+de"
    r"|libre\s+de"
    r"|no\s+participa"
    r")\b",
    re.IGNORECASE,
)


INCERTIDUMBRE_ESPECIAL = re.compile(
    r"\b(?:"
    r"no\s+se\s+puede\s+descartar"
    r"|no\s+es\s+posible\s+confirmar"
    r"|no\s+hay\s+informaci[oó]n"
    r"|informaci[oó]n\s+insuficiente"
    r"|sin\s+datos"
    r"|no\s+registrado"
    r"|no\s+registrada"
    r"|por\s+determinar"
    r"|a\s+descartar"
    r")\b",
    re.IGNORECASE,
)


FUTURO_ESPECIAL = re.compile(
    r"\b(?:"
    r"se\s+evaluar[aá]\s+iniciar"
    r"|se\s+considerar[aá]\s+iniciar"
    r"|pendiente\s+de\s+inicio"
    r"|posible\s+inicio"
    r"|se\s+recomienda\s+iniciar"
    r"|se\s+plantea\s+iniciar"
    r"|se\s+indicar[aá]"
    r"|inicio\s+previsto"
    r")\b",
    re.IGNORECASE,
)


PASADO_ESPECIAL = re.compile(
    r"\b(?:"
    r"utilizaba"
    r"|usaba"
    r"|recib[ií]a"
    r"|utiliz[oó]"
    r"|us[oó]\s+previamente"
    r"|antecedente\s+de"
    r"|tratamiento\s+previo"
    r"|fue\s+tratad[oa]"
    r"|hab[ií]a\s+recibido"
    r")\b",
    re.IGNORECASE,
)


def obtener_clausula(
    texto: str,
    inicio: int,
    fin: int,
) -> str:
    limite_izquierdo = 0
    limite_derecho = len(texto)

    for separador in LIMITE_CLAUSULA.finditer(texto):
        if separador.end() <= inicio:
            limite_izquierdo = separador.end()

        elif separador.start() >= fin:
            limite_derecho = separador.start()
            break

    return texto[
        limite_izquierdo:limite_derecho
    ].strip()


def clasificar_contexto(
    clausula: str,
) -> TipoContexto:
    if not clausula.strip():
        return TipoContexto.SIN_INFORMACION

    if p.ANTECEDENTE_FAMILIAR.search(clausula):
        return TipoContexto.FAMILIAR

    if FUTURO_ESPECIAL.search(clausula):
        return TipoContexto.FUTURO

    if (
        p.INCERTIDUMBRE.search(clausula)
        or INCERTIDUMBRE_ESPECIAL.search(clausula)
    ):
        return TipoContexto.INCIERTO

    if p.FUTURO.search(clausula):
        return TipoContexto.FUTURO

    if (
        p.NEGACION.search(clausula)
        or NEGACION_ESPECIAL.search(clausula)
        or p.RESULTADO_NEGATIVO.search(clausula)
    ):
        return TipoContexto.NEGADO

    if (
        p.PASADO.search(clausula)
        or PASADO_ESPECIAL.search(clausula)
    ):
        return TipoContexto.PASADO

    return TipoContexto.AFIRMADO


def extraer_menciones(
    texto: str,
    patron: re.Pattern,
) -> list[MencionClinica]:
    menciones: list[MencionClinica] = []

    for coincidencia in patron.finditer(texto):
        inicio, fin = coincidencia.span()

        clausula = obtener_clausula(
            texto,
            inicio,
            fin,
        )

        contexto = clasificar_contexto(
            clausula
        )

        menciones.append(
            MencionClinica(
                termino=coincidencia.group(),
                evidencia=clausula,
                contexto=contexto,
                inicio=inicio,
                fin=fin,
            )
        )

    return menciones


def resolver_contexto(
    menciones: list[MencionClinica],
) -> TipoContexto:
    if not menciones:
        return TipoContexto.SIN_INFORMACION

    contextos = {
        mencion.contexto
        for mencion in menciones
        if mencion.contexto != TipoContexto.FAMILIAR
    }

    if not contextos:
        return TipoContexto.FAMILIAR

    if (
        TipoContexto.AFIRMADO in contextos
        and TipoContexto.NEGADO in contextos
    ):
        return TipoContexto.CONTRADICTORIO

    if TipoContexto.INCIERTO in contextos:
        return TipoContexto.INCIERTO

    if TipoContexto.NEGADO in contextos:
        return TipoContexto.NEGADO

    if TipoContexto.AFIRMADO in contextos:
        return TipoContexto.AFIRMADO

    if TipoContexto.FUTURO in contextos:
        return TipoContexto.FUTURO

    if TipoContexto.PASADO in contextos:
        return TipoContexto.PASADO

    return TipoContexto.SIN_INFORMACION


def analizar_contexto(
    texto: str,
    patron: re.Pattern,
) -> TipoContexto:
    menciones = extraer_menciones(
        texto,
        patron,
    )

    return resolver_contexto(menciones)