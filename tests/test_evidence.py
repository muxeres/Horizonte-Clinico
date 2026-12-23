import pytest

from src.evidence import (
    contar_evidencias,
    evidencia_literal,
    evidencia_segura,
    validar_evidencias,
)
from src.extractor import extraer_criterios
from src.loader import load_clinical_notes
from src.privacy import ocultar_datos_personales


@pytest.fixture(scope="module")
def notas():
    return load_clinical_notes()


def test_evidencia_literal_valida():
    texto = "Paciente de 58 años con DM2."

    assert evidencia_literal(
        "Paciente de 58 años",
        texto,
    )


def test_evidencia_inventada():
    texto = "Paciente de 58 años con DM2."

    assert not evidencia_literal(
        "Paciente de 75 años",
        texto,
    )


def test_evidencia_alterada():
    texto = "HbA1c 8,4 %."

    assert not evidencia_literal(
        "HbA1c 8.4 %",
        texto,
    )


def test_evidencia_vacia():
    assert not evidencia_literal("", "Texto clínico")


def test_evidencia_espacios():
    assert not evidencia_literal("   ", "Texto clínico")


@pytest.mark.parametrize(
    "dato",
    [
        "prueba@example.org",
        "+56 9 1234 5678",
        "12.345.678-0",
        "[OCULTO]",
    ],
)
def test_evidencia_no_segura(dato):
    protegido = ocultar_datos_personales(dato)

    assert not evidencia_segura(
        dato,
        protegido,
    )


def test_validacion_dataset_original(notas):
    for nota in notas:
        criterios = extraer_criterios(nota)

        validar_evidencias(
            nota,
            criterios,
        )


def test_conteo_evidencias(notas):
    for nota in notas:
        criterios = extraer_criterios(nota)

        cantidad = contar_evidencias(criterios)

        assert 0 <= cantidad <= 7


def test_rechazo_evidencia_inventada(notas):
    nota = notas[0]

    criterios = extraer_criterios(nota)

    criterios.edad.evidencia = (
        "Fragmento inexistente en la nota original"
    )

    with pytest.raises(ValueError):
        validar_evidencias(
            nota,
            criterios,
        )


def test_preservacion_original(notas):
    for nota in notas:
        original = nota.model_dump()

        criterios = extraer_criterios(nota)

        validar_evidencias(
            nota,
            criterios,
        )

        assert nota.model_dump() == original