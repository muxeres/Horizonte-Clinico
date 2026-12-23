from typing import Final

import regex as re


FLAGS: Final = re.IGNORECASE | re.UNICODE


def compilar(patron: str) -> re.Pattern:
    return re.compile(patron, FLAGS)


NUMERO: Final = r"\d+(?:[.,]\d+)?"

COMPARADOR: Final = (
    r"(?:<=|>=|<|>|≤|≥|="
    r"|menor\s+(?:que|de)"
    r"|mayor\s+(?:que|de)"
    r"|inferior\s+a"
    r"|superior\s+a"
    r"|igual\s+a)"
)

MESES: Final = {
    "enero": 1,
    "febrero": 2,
    "marzo": 3,
    "abril": 4,
    "mayo": 5,
    "junio": 6,
    "julio": 7,
    "agosto": 8,
    "septiembre": 9,
    "setiembre": 9,
    "octubre": 10,
    "noviembre": 11,
    "diciembre": 12,
}

MES_TEXTO: Final = r"(?:" + "|".join(MESES) + r")"

NUMEROS_TEXTO: Final = {
    "un": 1,
    "una": 1,
    "uno": 1,
    "dos": 2,
    "tres": 3,
    "cuatro": 4,
    "cinco": 5,
    "seis": 6,
    "siete": 7,
    "ocho": 8,
    "nueve": 9,
    "diez": 10,
    "once": 11,
    "doce": 12,
}

CANTIDAD: Final = (
    r"(?:\d+|" + "|".join(NUMEROS_TEXTO) + r")"
)


EDAD: Final = compilar(
    r"\b(?:"
    r"paciente\s+(?:(?:hombre|mujer|masculino|femenino)"
    r"\s+)?(?:de\s+)?"
    r"|(?:hombre|mujer|varón|varon)\s+de\s+"
    r"|edad\s*[:=]?\s*"
    r")"
    r"(?P<edad>\d{1,3})\s*años?\b"
)

EDAD_EXPLICITA: Final = compilar(
    r"\bedad\s*[:=]\s*(?P<edad>\d{1,3})\b"
)

EDAD_EN_ANIOS: Final = compilar(
    r"\b(?P<edad>\d{1,3})\s+años?\s+de\s+edad\b"
)


DIABETES_TIPO_2: Final = compilar(
    r"\b(?:"
    r"diabetes(?:\s+mellitus)?\s*(?:tipo\s*)?(?:2|II)"
    r"|DM\s*[-.]?\s*(?:tipo\s*)?(?:2|II)"
    r"|E11(?:\.\d+)?"
    r")\b"
)

DIABETES_TIPO_1: Final = compilar(
    r"\b(?:"
    r"diabetes(?:\s+mellitus)?\s*(?:tipo\s*)?(?:1|I)"
    r"|DM\s*[-.]?\s*(?:tipo\s*)?(?:1|I)"
    r"|E10(?:\.\d+)?"
    r")\b"
)

DIAGNOSTICO: Final = compilar(
    r"\b(?:"
    r"diagnosticad[oa]"
    r"|diagn[oó]stico"
    r"|diagnosticaron"
    r"|diagnosticada\s+desde"
    r"|debut"
    r"|debut[oó]"
    r"|desde"
    r"|evoluci[oó]n"
    r")\b"
)


HBA1C: Final = compilar(
    r"\b(?:"
    r"Hb\s*[-]?\s*A\s*1\s*C"
    r"|A1C"
    r"|hemoglobina\s+"
    r"(?:glicada|glicosilada|glucosilada)"
    r")\b"
)

HBA1C_VALOR: Final = compilar(
    rf"{HBA1C.pattern}"
    r"(?:\s+(?:de|en|actual|reciente))?"
    r"\s*[:=]?\s*"
    rf"(?P<operador>{COMPARADOR})?"
    r"\s*"
    rf"(?P<valor>{NUMERO})"
    r"(?:\s*(?P<unidad>%|mmol/mol))?"
)


FUNCION_RENAL: Final = compilar(
    r"\b(?:"
    r"VFG"
    r"|TFGe?"
    r"|eGFR"
    r"|filtraci[oó]n\s+glomerular"
    r"|filtrado\s+glomerular"
    r"|tasa\s+de\s+filtraci[oó]n\s+glomerular"
    r"|velocidad\s+de\s+filtraci[oó]n\s+glomerular"
    r")\b"
)

VFG_VALOR: Final = compilar(
    rf"{FUNCION_RENAL.pattern}"
    r"(?:\s+estimad[ao])?"
    r"(?:\s+(?:de|en))?"
    r"\s*[:=]?\s*"
    rf"(?P<operador>{COMPARADOR})?"
    r"\s*"
    rf"(?P<valor>{NUMERO})"
    r"(?:\s*(?P<unidad>"
    r"mL\s*/\s*min"
    r"(?:\s*/\s*1[.,]73\s*m(?:²|2))?"
    r"))?"
)

INSUFICIENCIA_RENAL: Final = compilar(
    r"\b(?:"
    r"insuficiencia\s+renal"
    r"|enfermedad\s+renal\s+cr[oó]nica"
    r"|ERC"
    r"|IRC"
    r")\b"
)


INSULINA: Final = compilar(
    r"\b(?:"
    r"insulinas?"
    r"|insulinoterapia"
    r"|insulinodependiente"
    r"|insulinizad[oa]"
    r"|insul[ií]nic[oa]s?"
    r"|glargina"
    r"|detemir"
    r"|degludec"
    r"|lispro"
    r"|aspart"
    r"|glulisina"
    r"|NPH"
    r")\b"
)

USO_MEDICAMENTO: Final = compilar(
    r"\b(?:"
    r"usa"
    r"|utiliza"
    r"|recibe"
    r"|administra"
    r"|se\s+administra"
    r"|en\s+tratamiento\s+con"
    r"|tratamiento\s+actual"
    r"|medicamentos"
    r"|medicaci[oó]n"
    r"|terapia\s+con"
    r"|bajo\s+tratamiento\s+con"
    r")\b"
)

DOSIS_INSULINA: Final = compilar(
    rf"\b(?P<dosis>{NUMERO})\s*"
    r"(?:UI|U|unidades(?:\s+internacionales)?)\b"
)


EMBARAZO: Final = compilar(
    r"\b(?:"
    r"embarazo"
    r"|embarazada"
    r"|gestaci[oó]n"
    r"|gestante"
    r"|gravidez"
    r"|gestacional"
    r")\b"
)

PRUEBA_EMBARAZO: Final = compilar(
    r"\b(?:"
    r"(?:test|prueba)\s+de\s+embarazo"
    r"|beta\s*[-]?\s*hCG"
    r"|β\s*[-]?\s*hCG"
    r")\b"
)

RESULTADO_POSITIVO: Final = compilar(
    r"\b(?:positivo|positiva|confirmado|confirmada)\b"
)

RESULTADO_NEGATIVO: Final = compilar(
    r"\b(?:negativo|negativa|descartado|descartada)\b"
)


ESTUDIO_CLINICO: Final = compilar(
    r"\b(?:"
    r"estudios?\s+cl[ií]nicos?"
    r"|ensayos?\s+cl[ií]nicos?"
    r"|protocolos?\s+de\s+investigaci[oó]n"
    r"|estudios?\s+de\s+investigaci[oó]n"
    r"|investigaci[oó]n\s+cl[ií]nica"
    r"|estudio\s+[A-Z]+-\d+"
    r"|estudio\s+que\s+termin[oó]"
    r")\b"
)

PARTICIPACION: Final = compilar(
    r"\b(?:"
    r"participa"
    r"|particip[oó]"
    r"|participando"
    r"|participaci[oó]n"
    r"|incluid[oa]"
    r"|enrolad[oa]"
    r"|inscrit[oa]"
    r"|reclutad[oa]"
    r")\b"
)


NEGACION: Final = compilar(
    r"\b(?:"
    r"no"
    r"|sin"
    r"|niega"
    r"|nunca"
    r"|ausencia\s+de"
    r"|libre\s+de"
    r"|descarta"
    r"|negativ[oa]\s+para"
    r"|no\s+presenta"
    r"|no\s+refiere"
    r")\b"
)

INCERTIDUMBRE: Final = compilar(
    r"\b(?:"
    r"posible"
    r"|probable"
    r"|sospecha"
    r"|sospechoso"
    r"|pendiente"
    r"|se\s+desconoce"
    r"|desconocid[oa]"
    r"|sin\s+informaci[oó]n"
    r"|no\s+consta"
    r"|no\s+documentad[oa]"
    r"|no\s+se\s+descarta"
    r"|por\s+confirmar"
    r"|en\s+evaluaci[oó]n"
    r"|en\s+estudio"
    r"|sin\s+confirmar"
    r")\b"
)

ANTECEDENTE_FAMILIAR: Final = compilar(
    r"\b(?:"
    r"antecedentes?\s+familiares?"
    r"|madre"
    r"|padre"
    r"|herman[oa]s?"
    r"|abuel[oa]s?"
    r"|hij[oa]s?"
    r"|familiar(?:es)?"
    r")\b"
)

FUTURO: Final = compilar(
    r"\b(?:"
    r"se\s+considera"
    r"|se\s+considerar[aá]"
    r"|se\s+evaluar[aá]"
    r"|se\s+planea"
    r"|se\s+propone"
    r"|se\s+iniciar[aá]"
    r"|iniciar[aá]"
    r"|pr[oó]ximamente"
    r"|candidat[oa]\s+a"
    r"|plan\s+de\s+inicio"
    r")\b"
)

PASADO: Final = compilar(
    r"\b(?:"
    r"anteriormente"
    r"|previamente"
    r"|suspendid[oa]"
    r"|suspendi[oó]"
    r"|suspensi[oó]n"
    r"|finaliz[oó]"
    r"|termin[oó]"
    r"|dej[oó]\s+de"
    r"|hist[oó]rico"
    r"|previo"
    r")\b"
)

ACTUALIDAD: Final = compilar(
    r"\b(?:"
    r"actualmente"
    r"|actual"
    r"|vigente"
    r"|en\s+curso"
    r"|a\s+la\s+fecha"
    r"|al\s+momento"
    r"|hoy"
    r")\b"
)

CONTRASTE: Final = compilar(
    r"\b(?:"
    r"pero"
    r"|sin\s+embargo"
    r"|aunque"
    r"|no\s+obstante"
    r"|en\s+cambio"
    r")\b"
)


FECHA_ISO: Final = compilar(
    r"\b(?P<anio>\d{4})-"
    r"(?P<mes>\d{1,2})-"
    r"(?P<dia>\d{1,2})\b"
)

FECHA_NUMERICA: Final = compilar(
    r"\b(?P<dia>\d{1,2})[/-]"
    r"(?P<mes>\d{1,2})[/-]"
    r"(?P<anio>\d{4})\b"
)

FECHA_TEXTUAL: Final = compilar(
    r"\b(?:(?P<dia>\d{1,2})\s+de\s+)?"
    rf"(?P<mes>{MES_TEXTO})"
    r"\s+(?:de\s+)?"
    r"(?P<anio>\d{4})\b"
)

ANIO: Final = compilar(
    r"\b(?P<anio>(?:19|20)\d{2})\b"
)

DURACION: Final = compilar(
    rf"\b(?P<cantidad>{CANTIDAD})\s+"
    r"(?P<unidad>"
    r"años?|mes(?:es)?|semanas?|d[ií]as?"
    r")\b"
)

TIEMPO_RELATIVO: Final = compilar(
    rf"\bhace\s+(?P<cantidad>{CANTIDAD})\s+"
    r"(?P<unidad>"
    r"años?|mes(?:es)?|semanas?|d[ií]as?"
    r")\b"
)

SEPARADOR_ORACIONES: Final = compilar(
    r"(?<!\d)\.(?=\s|$)"
    r"|(?<=\d)\.(?!\d)(?=\s|$)"
    r"|[;\n]+"
)