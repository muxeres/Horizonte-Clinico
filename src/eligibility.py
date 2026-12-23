from src.schemas import (
    ClinicalCriteria,
    CriterionStatus,
    EligibilityStatus,
)


INCLUSIONES = (
    "edad",
    "diagnostico",
    "hba1c",
)

EXCLUSIONES = (
    "embarazo",
    "renal",
    "insulina",
    "otro_estudio",
)


def obtener_incumplimientos(
    criterios: ClinicalCriteria,
) -> list[str]:
    incumplimientos = []

    for nombre in INCLUSIONES:
        criterio = getattr(criterios, nombre)

        if criterio.estado == CriterionStatus.NO_CUMPLE:
            incumplimientos.append(nombre)

    for nombre in EXCLUSIONES:
        criterio = getattr(criterios, nombre)

        if criterio.estado == CriterionStatus.CUMPLE:
            incumplimientos.append(nombre)

    return incumplimientos


def obtener_faltantes(
    criterios: ClinicalCriteria,
) -> list[str]:
    return [
        nombre
        for nombre, criterio in criterios
        if criterio.estado == CriterionStatus.SIN_INFO
    ]


def determinar_elegibilidad(
    criterios: ClinicalCriteria,
) -> EligibilityStatus:
    if obtener_incumplimientos(criterios):
        return EligibilityStatus.NO_CANDIDATO

    if obtener_faltantes(criterios):
        return EligibilityStatus.REVISAR

    for nombre in INCLUSIONES:
        estado = getattr(criterios, nombre).estado

        if estado != CriterionStatus.CUMPLE:
            return EligibilityStatus.REVISAR

    for nombre in EXCLUSIONES:
        estado = getattr(criterios, nombre).estado

        permitidos = {CriterionStatus.NO_CUMPLE}

        if nombre == "embarazo":
            permitidos.add(CriterionStatus.NO_APLICA)

        if estado not in permitidos:
            return EligibilityStatus.REVISAR

    return EligibilityStatus.CANDIDATO