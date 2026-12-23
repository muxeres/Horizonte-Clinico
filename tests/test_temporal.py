from datetime import date

import pytest

from src.config import REFERENCE_DATE
from src.extraction.temporal import (
    convertir_cantidad,
    evaluar_antiguedad_diagnostico,
    evaluar_participacion_reciente,
    extraer_intervalo,
    interpretar_duracion,
    interpretar_fecha,
)
from src.schemas import CriterionStatus


def test_fecha_referencia():
    assert REFERENCE_DATE == date(2026, 12, 16)


@pytest.mark.parametrize(
    "texto,esperado",
    [
        ("1", 1),
        ("18", 18),
        ("un", 1),
        ("una", 1),
        ("tres", 3),
        ("seis", 6),
        ("doce", 12),
        ("desconocido", None),
    ],
)
def test_conversion_cantidades(texto, esperado):
    assert convertir_cantidad(texto) == esperado


@pytest.mark.parametrize(
    "texto,inicio,fin",
    [
        (
            "2020-04-15",
            date(2020, 4, 15),
            date(2020, 4, 15),
        ),
        (
            "15/04/2020",
            date(2020, 4, 15),
            date(2020, 4, 15),
        ),
        (
            "15-04-2020",
            date(2020, 4, 15),
            date(2020, 4, 15),
        ),
        (
            "15 de abril de 2020",
            date(2020, 4, 15),
            date(2020, 4, 15),
        ),
        (
            "abril de 2020",
            date(2020, 4, 1),
            date(2020, 4, 30),
        ),
        (
            "febrero de 2024",
            date(2024, 2, 1),
            date(2024, 2, 29),
        ),
        (
            "febrero de 2025",
            date(2025, 2, 1),
            date(2025, 2, 28),
        ),
        (
            "desde 2019",
            date(2019, 1, 1),
            date(2019, 12, 31),
        ),
        (
            "diciembre de 2025",
            date(2025, 12, 1),
            date(2025, 12, 31),
        ),
    ],
)
def test_fechas_absolutas(texto, inicio, fin):
    resultado = interpretar_fecha(texto)

    assert resultado is not None
    assert resultado.inicio == inicio
    assert resultado.fin == fin
    assert resultado.evidencia in texto


@pytest.mark.parametrize(
    "texto,esperado",
    [
        ("hace un año", date(2025, 12, 16)),
        ("hace tres años", date(2023, 12, 16)),
        ("hace seis meses", date(2026, 6, 16)),
        ("18 meses", date(2025, 6, 16)),
        ("12 meses de evolución", date(2025, 12, 16)),
        ("hace dos semanas", date(2026, 12, 2)),
        ("hace 10 días", date(2026, 12, 6)),
        ("hace 30 dias", date(2026, 11, 16)),
    ],
)
def test_fechas_relativas(texto, esperado):
    resultado = interpretar_duracion(texto)

    assert resultado is not None
    assert resultado.inicio == esperado
    assert resultado.fin == esperado
    assert resultado.evidencia in texto


@pytest.mark.parametrize(
    "texto,esperado",
    [
        ("11 meses", CriterionStatus.NO_CUMPLE),
        ("12 meses", CriterionStatus.CUMPLE),
        ("13 meses", CriterionStatus.CUMPLE),
        ("hace un año", CriterionStatus.CUMPLE),
        ("hace tres años", CriterionStatus.CUMPLE),
        ("desde 2020", CriterionStatus.CUMPLE),
        ("16/12/2025", CriterionStatus.CUMPLE),
        ("17/12/2025", CriterionStatus.NO_CUMPLE),
        ("15/12/2025", CriterionStatus.CUMPLE),
        ("noviembre de 2025", CriterionStatus.CUMPLE),
        ("diciembre de 2025", CriterionStatus.SIN_INFO),
        ("enero de 2026", CriterionStatus.NO_CUMPLE),
        ("enero de 2027", CriterionStatus.SIN_INFO),
        ("sin fecha registrada", CriterionStatus.SIN_INFO),
    ],
)
def test_antiguedad_diagnostico(texto, esperado):
    intervalo = extraer_intervalo(texto)

    resultado = evaluar_antiguedad_diagnostico(
        intervalo
    )

    assert resultado == esperado


@pytest.mark.parametrize(
    "texto,esperado",
    [
        ("hace cinco meses", CriterionStatus.CUMPLE),
        ("hace seis meses", CriterionStatus.CUMPLE),
        ("hace siete meses", CriterionStatus.NO_CUMPLE),
        ("16/06/2026", CriterionStatus.CUMPLE),
        ("15/06/2026", CriterionStatus.NO_CUMPLE),
        ("17/06/2026", CriterionStatus.CUMPLE),
        ("enero de 2025", CriterionStatus.NO_CUMPLE),
        ("junio de 2026", CriterionStatus.SIN_INFO),
        ("julio de 2026", CriterionStatus.CUMPLE),
        ("enero de 2027", CriterionStatus.SIN_INFO),
        ("fecha desconocida", CriterionStatus.SIN_INFO),
    ],
)
def test_participacion_reciente(texto, esperado):
    intervalo = extraer_intervalo(texto)

    resultado = evaluar_participacion_reciente(
        intervalo
    )

    assert resultado == esperado


@pytest.mark.parametrize(
    "texto",
    [
        "31/02/2026",
        "2025-02-29",
        "32/01/2020",
        "2020-13-01",
        "sin información",
        "",
    ],
)
def test_fechas_invalidas(texto):
    assert interpretar_fecha(texto) is None


def test_determinismo_temporal():
    texto = "Diagnosticada en marzo de 2020"

    primera = extraer_intervalo(texto)
    segunda = extraer_intervalo(texto)

    assert primera == segunda


def test_preservacion_evidencia():
    texto = (
        "Diabetes mellitus tipo 2 "
        "diagnosticada en marzo de 2020."
    )

    resultado = extraer_intervalo(texto)

    assert resultado is not None
    assert resultado.evidencia == "marzo de 2020"
    assert resultado.evidencia in texto