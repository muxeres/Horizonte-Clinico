import re

from src.extraction.diagnosis import extraer_diagnostico
from src.extraction.exclusions import (
    extraer_embarazo,
    extraer_insulina,
    extraer_otro_estudio,
    extraer_renal,
)
from src.extraction.numeric import (
    extraer_edad,
    extraer_hba1c,
)
from src.privacy import ocultar_datos_personales
from src.schemas import ClinicalCriteria, ClinicalNote


def obtener_valor_edad(
    evidencia: str | None,
) -> int | None:
    if not evidencia:
        return None

    coincidencia = re.search(
        r"\b\d{1,3}\b",
        evidencia,
    )

    if coincidencia is None:
        return None

    return int(coincidencia.group())


def extraer_criterios(
    nota: ClinicalNote,
) -> ClinicalCriteria:
    texto = ocultar_datos_personales(
        nota.texto
    )

    edad = extraer_edad(texto)

    valor_edad = obtener_valor_edad(
        edad.evidencia
    )

    return ClinicalCriteria(
        edad=edad,
        diagnostico=extraer_diagnostico(texto),
        hba1c=extraer_hba1c(texto),
        embarazo=extraer_embarazo(
            texto=texto,
            sexo_biologico_codigo=nota.sexo_biologico_codigo,
            edad=valor_edad,
            evidencia_edad=edad.evidencia,
        ),
        renal=extraer_renal(texto),
        insulina=extraer_insulina(texto),
        otro_estudio=extraer_otro_estudio(texto),
    )