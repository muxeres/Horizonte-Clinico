from datetime import date

import pytest

from src.config import DIAGNOSIS_CODE
from src.extraction.diagnosis import (
    extraer_diagnostico,
    extraer_fecha_diagnostico,
    identificar_diagnosticos,
)
from src.loader import (
    load_clinical_notes,
    load_ground_truth,
)
from src.privacy import ocultar_datos_personales
from src.schemas import CriterionStatus
from src.extraction.context import (
    TipoContexto,
    clasificar_contexto,
    obtener_clausula,
)

CUMPLE = CriterionStatus.CUMPLE
NO_CUMPLE = CriterionStatus.NO_CUMPLE
SIN_INFO = CriterionStatus.SIN_INFO


@pytest.fixture(scope="module")
def notas():
    return {
        nota.nota_id: nota
        for nota in load_clinical_notes()
    }


@pytest.fixture(scope="module")
def etiquetas():
    return {
        etiqueta.nota_id: etiqueta
        for etiqueta in load_ground_truth()
    }


@pytest.mark.parametrize(
    "texto",
    [
        "Diabetes mellitus tipo 2 desde 2020.",
        "Diabetes tipo 2 desde 2018.",
        "DM2 desde 2019.",
        "DMII desde 2020.",
        "DM tipo 2 desde 2017.",
        "Diabetes mellitus tipo II desde 2016.",
        "E11 desde 2021.",
        "E11.9 desde 2020.",
        "DM2 diagnosticada en marzo de 2020.",
        "DM2 diagnosticada el 15/04/2020.",
        "DM2 diagnosticada en 2020-04-15.",
        "DM2 diagnosticada hace tres años.",
        "DM2 de 18 meses de evolución.",
        "DM2 hace un año.",
    ],
)
def test_diagnostico_confirmado(texto):
    resultado = extraer_diagnostico(texto)

    assert resultado.estado == CUMPLE
    assert resultado.evidencia in texto


@pytest.mark.parametrize(
    "texto",
    [
        "Diabetes mellitus tipo 1 desde 2009.",
        "DM1 desde 2015.",
        "Diabetes tipo I desde 2020.",
        "E10 desde 2018.",
        "DM2 diagnosticada en octubre de 2026.",
        "DM2 diagnosticada hace seis meses.",
        "DM2 de 11 meses de evolución.",
        "DM2 desde 17/12/2025.",
        "Niega diabetes tipo 2.",
        "No presenta DM2.",
    ],
)
def test_diagnostico_no_cumple(texto):
    resultado = extraer_diagnostico(texto)

    assert resultado.estado == NO_CUMPLE
    assert resultado.evidencia in texto


@pytest.mark.parametrize(
    "texto",
    [
        "",
        "Paciente en control regular.",
        "Diabetes mellitus sin especificar.",
        "DM2 en control regular.",
        "Diabetes tipo 2.",
        "Sospecha de diabetes tipo 2.",
        "Posible DM2 desde 2020.",
        "Madre con diabetes tipo 2 desde 2010.",
        "Padre con DM2 desde 2005.",
        "Antecedentes familiares de DM2.",
        "No se descarta diabetes tipo 2.",
        "DM2 diagnosticada en diciembre de 2025.",
        "DM2 desde 2030.",
        "DM2 desde 31/02/2025.",
        "DM2 desde 2018. DM2 desde 2026.",
        "DM1 desde 2010. DM2 desde 2020.",
        "DM2 desde 2020. Niega DM2.",
    ],
)
def test_diagnostico_incierto(texto):
    resultado = extraer_diagnostico(texto)

    assert resultado.estado == SIN_INFO


@pytest.mark.parametrize(
    "texto,esperado",
    [
        ("DM2 desde 15/12/2025.", CUMPLE),
        ("DM2 desde 16/12/2025.", CUMPLE),
        ("DM2 desde 17/12/2025.", NO_CUMPLE),
        ("DM2 hace 11 meses.", NO_CUMPLE),
        ("DM2 hace 12 meses.", CUMPLE),
        ("DM2 hace 13 meses.", CUMPLE),
        ("DM2 desde noviembre de 2025.", CUMPLE),
        ("DM2 desde diciembre de 2025.", SIN_INFO),
        ("DM2 desde enero de 2026.", NO_CUMPLE),
    ],
)
def test_fronteras_diagnostico(texto, esperado):
    resultado = extraer_diagnostico(texto)

    assert resultado.estado == esperado


@pytest.mark.parametrize(
    "texto,codigo",
    [
        ("DM2 desde 2019.", "E11"),
        ("Diabetes mellitus tipo II.", "E11"),
        ("E11.9 desde 2018.", "E11"),
        ("DM1 desde 2009.", "E10"),
        ("Diabetes mellitus tipo I.", "E10"),
    ],
)
def test_codificacion_diagnostica(texto, codigo):
    diagnosticos = identificar_diagnosticos(texto)

    assert len(diagnosticos) == 1
    assert diagnosticos[0].codigo == codigo


def test_codigo_estudio():
    assert DIAGNOSIS_CODE == "E11"


def test_fecha_diagnostico():
    texto = "DM2 diagnosticada en marzo de 2020."

    intervalo = extraer_fecha_diagnostico(texto)

    assert intervalo is not None
    assert intervalo.inicio == date(2020, 3, 1)
    assert intervalo.fin == date(2020, 3, 31)


def test_fecha_consulta_independiente():
    texto = (
        "Control ambulatorio del 10 de diciembre de 2026. "
        "Paciente de 58 años. "
        "DM2 diagnosticada en marzo de 2020."
    )

    resultado = extraer_diagnostico(texto)

    assert resultado.estado == CUMPLE
    assert "marzo de 2020" in resultado.evidencia
    assert "diciembre de 2026" not in resultado.evidencia


def test_edad_no_interpretada_como_antiguedad():
    texto = "Paciente de 65 años. DM2 en control regular."

    resultado = extraer_diagnostico(texto)

    assert resultado.estado == SIN_INFO


def test_diferenciacion_familiar():
    texto = (
        "Madre con DM1 desde 2005. "
        "Paciente con DM2 desde 2018."
    )

    resultado = extraer_diagnostico(texto)

    assert resultado.estado == CUMPLE


def test_fechas_compatibles():
    texto = (
        "DM2 desde 2020. "
        "DM2 diagnosticada en marzo de 2020."
    )

    resultado = extraer_diagnostico(texto)

    assert resultado.estado == CUMPLE
    assert "marzo de 2020" in resultado.evidencia


def test_regresion_diagnostico_original(
    notas,
    etiquetas,
):
    errores = []

    for nota_id, etiqueta in etiquetas.items():
        texto = ocultar_datos_personales(
            notas[nota_id].texto
        )

        resultado = extraer_diagnostico(texto)

        if resultado.estado != etiqueta.diagnostico:
            errores.append(
                f"{nota_id} | "
                f"esperado={etiqueta.diagnostico.value} | "
                f"obtenido={resultado.estado.value}"
            )

    assert not errores, "\n".join(errores)


def test_evidencias_literales(notas):
    for nota in notas.values():
        texto = ocultar_datos_personales(nota.texto)

        resultado = extraer_diagnostico(texto)

        if resultado.evidencia:
            assert resultado.evidencia in nota.texto
            assert "[OCULTO]" not in resultado.evidencia
            assert "@" not in resultado.evidencia


def test_determinismo_diagnostico(notas):
    for nota in notas.values():
        texto = ocultar_datos_personales(nota.texto)

        primera = extraer_diagnostico(texto)
        segunda = extraer_diagnostico(texto)

        assert primera == segunda


def test_inmutabilidad_diagnostico(notas):
    for nota in notas.values():
        original = nota.model_dump()

        texto = ocultar_datos_personales(nota.texto)

        extraer_diagnostico(texto)

        assert nota.model_dump() == original