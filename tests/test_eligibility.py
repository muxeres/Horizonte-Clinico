import pytest

from src.eligibility import (
    determinar_elegibilidad,
    obtener_faltantes,
    obtener_incumplimientos,
)
from src.schemas import (
    ClinicalCriteria,
    CriterionResult,
    CriterionStatus,
    EligibilityStatus,
)


CUMPLE = CriterionStatus.CUMPLE
NO_CUMPLE = CriterionStatus.NO_CUMPLE
SIN_INFO = CriterionStatus.SIN_INFO
NO_APLICA = CriterionStatus.NO_APLICA


def crear_criterio(estado):
    return CriterionResult(
        estado=estado,
        evidencia=(
            "Evidencia sintética de prueba"
            if estado in {CUMPLE, NO_CUMPLE}
            else None
        ),
    )


@pytest.fixture
def candidato():
    return ClinicalCriteria(
        edad=crear_criterio(CUMPLE),
        diagnostico=crear_criterio(CUMPLE),
        hba1c=crear_criterio(CUMPLE),
        embarazo=crear_criterio(NO_APLICA),
        renal=crear_criterio(NO_CUMPLE),
        insulina=crear_criterio(NO_CUMPLE),
        otro_estudio=crear_criterio(NO_CUMPLE),
    )


def test_candidato_valido(candidato):
    assert (
        determinar_elegibilidad(candidato)
        == EligibilityStatus.CANDIDATO
    )


@pytest.mark.parametrize(
    "campo",
    ["edad", "diagnostico", "hba1c"],
)
def test_incumplimiento_inclusion(candidato, campo):
    setattr(
        candidato,
        campo,
        crear_criterio(NO_CUMPLE),
    )

    assert (
        determinar_elegibilidad(candidato)
        == EligibilityStatus.NO_CANDIDATO
    )


@pytest.mark.parametrize(
    "campo",
    ["embarazo", "renal", "insulina", "otro_estudio"],
)
def test_exclusion_confirmada(candidato, campo):
    setattr(
        candidato,
        campo,
        crear_criterio(CUMPLE),
    )

    assert (
        determinar_elegibilidad(candidato)
        == EligibilityStatus.NO_CANDIDATO
    )


@pytest.mark.parametrize(
    "campo",
    [
        "edad",
        "diagnostico",
        "hba1c",
        "embarazo",
        "renal",
        "insulina",
        "otro_estudio",
    ],
)
def test_informacion_ausente(candidato, campo):
    setattr(
        candidato,
        campo,
        crear_criterio(SIN_INFO),
    )

    assert (
        determinar_elegibilidad(candidato)
        == EligibilityStatus.REVISAR
    )


def test_prioridad_exclusion(candidato):
    candidato.hba1c = crear_criterio(SIN_INFO)
    candidato.insulina = crear_criterio(CUMPLE)

    assert (
        determinar_elegibilidad(candidato)
        == EligibilityStatus.NO_CANDIDATO
    )


def test_identificacion_faltantes(candidato):
    candidato.renal = crear_criterio(SIN_INFO)

    assert obtener_faltantes(candidato) == ["renal"]


def test_identificacion_incumplimientos(candidato):
    candidato.edad = crear_criterio(NO_CUMPLE)
    candidato.insulina = crear_criterio(CUMPLE)

    assert obtener_incumplimientos(candidato) == [
        "edad",
        "insulina",
    ]


def test_no_aplica_invalido(candidato):
    candidato.renal = crear_criterio(NO_APLICA)

    assert (
        determinar_elegibilidad(candidato)
        == EligibilityStatus.REVISAR
    )