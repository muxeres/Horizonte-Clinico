import re

from src.privacy import ocultar_datos_personales
from src.schemas import ClinicalNote, EligibilityStatus


def clasificar_baseline(
    nota: ClinicalNote,
) -> EligibilityStatus:
    texto = ocultar_datos_personales(
        nota.texto
    ).casefold()

    diagnostico = re.search(
        r"\b(?:diabetes mellitus tipo 2|diabetes tipo 2|dm2|e11)\b",
        texto,
    )

    if not diagnostico:
        return EligibilityStatus.REVISAR

    exclusiones = (
        "insulina",
        "embarazo",
        "insuficiencia renal grave",
        "participa actualmente",
    )

    if any(
        palabra in texto
        for palabra in exclusiones
    ):
        return EligibilityStatus.NO_CANDIDATO

    if (
        "hba1c" not in texto
        and "hemoglobina glicosilada" not in texto
    ):
        return EligibilityStatus.REVISAR

    return EligibilityStatus.CANDIDATO


def ejecutar_baseline(
    notas: list[ClinicalNote],
) -> dict[str, EligibilityStatus]:
    return {
        nota.nota_id: clasificar_baseline(nota)
        for nota in notas
    }