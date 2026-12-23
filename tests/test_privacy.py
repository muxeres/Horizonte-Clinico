import pytest

from src.loader import load_clinical_notes
from src.privacy import ocultar_datos_personales


@pytest.fixture(scope="module")
def notas():
    return load_clinical_notes()


def test_total_notas(notas):
    assert len(notas) == 60


def test_notas_protegidas(notas):
    protegidas = sum(
        nota.texto != ocultar_datos_personales(nota.texto)
        for nota in notas
    )

    assert protegidas == 10


def test_eliminacion_datos_contacto(notas):
    for nota in notas:
        texto = ocultar_datos_personales(nota.texto)

        assert "datos de contacto:" not in texto.lower()
        assert "@" not in texto
        assert "+56" not in texto


def test_preservacion_texto_clinico(notas):
    for nota in notas:
        original = nota.texto
        clinico, separador, _ = original.partition("Datos de contacto:")
        esperado = clinico + ("[OCULTO]" if separador else "")

        assert ocultar_datos_personales(original) == esperado


def test_idempotencia(notas):
    for nota in notas:
        primera = ocultar_datos_personales(nota.texto)
        segunda = ocultar_datos_personales(primera)

        assert primera == segunda


@pytest.mark.parametrize(
    "dato",
    [
        "12.345.678-0",
        "12345678-K",
        "prueba@example.org",
        "+56 9 1234 5678",
        "912345678",
    ],
)
def test_identificadores_individuales(dato):
    assert ocultar_datos_personales(dato) == "[OCULTO]"