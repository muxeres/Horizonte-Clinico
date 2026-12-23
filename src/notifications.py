from src.config import MAX_NOTIFICATION_WORDS
from src.eligibility import (
    EXCLUSIONES,
    INCLUSIONES,
    obtener_faltantes,
    obtener_incumplimientos,
)
from src.schemas import (
    CriterionStatus,
    EligibilityStatus,
    MedicalNotification,
    ScreeningResult,
)


NOMBRES = {
    "edad": "edad",
    "diagnostico": "diagnóstico y antigüedad",
    "hba1c": "HbA1c",
    "embarazo": "embarazo",
    "renal": "insuficiencia renal grave",
    "insulina": "uso de insulina",
    "otro_estudio": "otro estudio reciente",
}


RESULTADOS = {
    EligibilityStatus.CANDIDATO: "Posible candidato",
    EligibilityStatus.NO_CANDIDATO: "No candidato",
    EligibilityStatus.REVISAR: "Requiere revisión",
}


def describir_criterios(
    nombres: list[str],
) -> str:
    if not nombres:
        return "ninguno"

    return ", ".join(
        NOMBRES[nombre]
        for nombre in nombres
    )


def generar_aviso(
    resultado: ScreeningResult,
) -> MedicalNotification:
    criterios = resultado.criterios

    cumplidos = [
        nombre
        for nombre in INCLUSIONES
        if getattr(criterios, nombre).estado
        == CriterionStatus.CUMPLE
    ]

    descartadas = [
        nombre
        for nombre in EXCLUSIONES
        if getattr(criterios, nombre).estado
        == CriterionStatus.NO_CUMPLE
    ]

    faltantes = obtener_faltantes(criterios)
    incumplimientos = obtener_incumplimientos(criterios)

    partes = [
        f"{resultado.paciente_id}.",
        f"{RESULTADOS[resultado.resultado]}.",
        f"Inclusiones cumplidas: {describir_criterios(cumplidos)}.",
        f"Exclusiones ausentes: {describir_criterios(descartadas)}.",
        f"Datos pendientes: {describir_criterios(faltantes)}.",
    ]

    if incumplimientos:
        partes.append(
            "Criterios desfavorables: "
            f"{describir_criterios(incumplimientos)}."
        )

    if resultado.resultado != EligibilityStatus.NO_CANDIDATO:
        partes.append("Solicitar revisión médica.")

    mensaje = " ".join(partes)

    if len(mensaje.split()) > MAX_NOTIFICATION_WORDS:
        raise ValueError(
            "El aviso supera el límite de palabras."
        )

    return MedicalNotification(
        paciente_id=resultado.paciente_id,
        medico_id=resultado.medico_id,
        mensaje=mensaje,
    )