from decimal import Decimal

import pytest

from src.extraction import patterns as p
from src.extraction.numeric import (
    convertir_decimal,
    extraer_edad,
    extraer_hba1c,
    extraer_mediciones,
    extraer_vfg,
    normalizar_operador,
    normalizar_unidad,
    seleccionar_medicion,
)
from src.loader import (
    load_clinical_notes,
    load_ground_truth,
)
from src.privacy import ocultar_datos_personales
from src.schemas import CriterionStatus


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
    "valor,esperado",
    [
        ("8,4", Decimal("8.4")),
        ("8.4", Decimal("8.4")),
        ("10", Decimal("10")),
        ("7,50", Decimal("7.50")),
        (" 9,2 ", Decimal("9.2")),
        ("0", Decimal("0")),
        ("", None),
        ("abc", None),
        ("NaN", None),
        ("8,4,5", None),
        ("-1", None),
    ],
)
def test_conversion_decimal(valor, esperado):
    assert convertir_decimal(valor) == esperado


@pytest.mark.parametrize(
    "operador,esperado",
    [
        (None, "="),
        ("=", "="),
        ("<", "<"),
        (">", ">"),
        ("<=", "<="),
        (">=", ">="),
        ("≤", "<="),
        ("≥", ">="),
        ("menor de", "<"),
        ("mayor que", ">"),
        ("inferior a", "<"),
        ("superior a", ">"),
        ("igual a", "="),
        ("desconocido", None),
    ],
)
def test_normalizacion_operadores(
    operador,
    esperado,
):
    assert normalizar_operador(operador) == esperado


@pytest.mark.parametrize(
    "unidad,esperado",
    [
        ("%", "%"),
        ("mL/min", "ml/min"),
        ("ML / MIN", "ml/min"),
        ("mmol/mol", "mmol/mol"),
        ("mL/min/1,73m²", "ml/min/1.73m2"),
        (None, None),
    ],
)
def test_normalizacion_unidades(unidad, esperado):
    assert normalizar_unidad(unidad) == esperado


@pytest.mark.parametrize(
    "texto,esperado",
    [
        ("Paciente de 39 años", NO_CUMPLE),
        ("Paciente de 40 años", CUMPLE),
        ("Paciente de 41 años", CUMPLE),
        ("Paciente de 74 años", CUMPLE),
        ("Paciente de 75 años", CUMPLE),
        ("Paciente de 76 años", NO_CUMPLE),
        ("Paciente mujer de 58 años", CUMPLE),
        ("Paciente hombre de 65 años", CUMPLE),
        ("Edad: 50", CUMPLE),
        ("60 años de edad", CUMPLE),
        ("Edad desconocida", SIN_INFO),
        ("Paciente sin edad registrada", SIN_INFO),
        ("Edad: 50. Edad: 80.", SIN_INFO),
    ],
)
def test_extraccion_edad(texto, esperado):
    resultado = extraer_edad(texto)

    assert resultado.estado == esperado

    if resultado.evidencia:
        assert resultado.evidencia in texto


@pytest.mark.parametrize(
    "texto,esperado",
    [
        ("HbA1c 7,4 %", NO_CUMPLE),
        ("HbA1c 7,5 %", CUMPLE),
        ("HbA1c 7,6 %", CUMPLE),
        ("HbA1c 9,9 %", CUMPLE),
        ("HbA1c 10,0 %", CUMPLE),
        ("HbA1c 10,1 %", NO_CUMPLE),
        ("HbA1c 8.4%", CUMPLE),
        ("HbA1c: 9.2", CUMPLE),
        ("Hb A1c 8,7 %", CUMPLE),
        ("A1C 8.0 %", CUMPLE),
        ("Hemoglobina glicada 8,4", CUMPLE),
        ("Hemoglobina glicosilada 8.4", CUMPLE),
        ("Hemoglobina glucosilada 9,1 %", CUMPLE),
        ("HbA1c pendiente", SIN_INFO),
        ("HbA1c sin resultado", SIN_INFO),
        ("HbA1c 64 mmol/mol", SIN_INFO),
        ("HbA1c < 7,5 %", NO_CUMPLE),
        ("HbA1c > 10 %", NO_CUMPLE),
        ("HbA1c ≥ 8 %", SIN_INFO),
        ("HbA1c ≤ 9 %", SIN_INFO),
        ("HbA1c 8 %. HbA1c 11 %.", SIN_INFO),
        ("HbA1c 8 %. HbA1c 8 %.", CUMPLE),
    ],
)
def test_extraccion_hba1c(texto, esperado):
    resultado = extraer_hba1c(texto)

    assert resultado.estado == esperado

    if resultado.evidencia:
        assert resultado.evidencia in texto


@pytest.mark.parametrize(
    "texto,esperado",
    [
        ("VFG estimada 29,9 mL/min", CUMPLE),
        ("VFG estimada 30 mL/min", NO_CUMPLE),
        ("VFG estimada 30,1 mL/min", NO_CUMPLE),
        ("VFG 15 mL/min", CUMPLE),
        ("VFG 90 mL/min", NO_CUMPLE),
        ("TFG 25 mL/min", CUMPLE),
        ("TFGe 40 mL/min", NO_CUMPLE),
        ("eGFR 72 mL/min", NO_CUMPLE),
        ("VFG < 30 mL/min", CUMPLE),
        ("VFG ≤ 29 mL/min", CUMPLE),
        ("VFG ≤ 30 mL/min", SIN_INFO),
        ("VFG ≥ 30 mL/min", NO_CUMPLE),
        ("VFG > 30 mL/min", NO_CUMPLE),
        ("VFG < 60 mL/min", SIN_INFO),
        ("VFG pendiente", SIN_INFO),
        ("VFG 25", SIN_INFO),
        ("VFG 25 mL/min/1,73 m²", SIN_INFO),
        ("VFG 25 mL/min. VFG 60 mL/min.", SIN_INFO),
    ],
)
def test_extraccion_vfg(texto, esperado):
    resultado = extraer_vfg(texto)

    assert resultado.estado == esperado

    if resultado.evidencia:
        assert resultado.evidencia in texto


def test_mediciones_vacias():
    resultado = seleccionar_medicion([])

    assert resultado is None


def test_mediciones_contradictorias():
    texto = "HbA1c 8,4 %. HbA1c 11,2 %."

    mediciones = extraer_mediciones(
        texto,
        p.HBA1C_VALOR,
    )

    assert len(mediciones) == 2
    assert seleccionar_medicion(mediciones) is None


def test_preservacion_posiciones():
    texto = "Exámenes recientes: HbA1c 8,4 %."

    mediciones = extraer_mediciones(
        texto,
        p.HBA1C_VALOR,
    )

    assert len(mediciones) == 1

    medicion = mediciones[0]

    assert (
        texto[medicion.inicio:medicion.fin]
        == medicion.evidencia
    )


@pytest.mark.parametrize(
    "campo,funcion",
    [
        ("edad", extraer_edad),
        ("hba1c", extraer_hba1c),
        ("renal", extraer_vfg),
    ],
)
def test_regresion_etiquetas_originales(
    campo,
    funcion,
    notas,
    etiquetas,
):
    errores = []

    for nota_id, etiqueta in etiquetas.items():
        texto = ocultar_datos_personales(
            notas[nota_id].texto
        )

        resultado = funcion(texto)
        esperado = getattr(etiqueta, campo)

        if resultado.estado != esperado:
            errores.append(
                f"{nota_id} | {campo} | "
                f"esperado={esperado.value} | "
                f"obtenido={resultado.estado.value}"
            )

    assert not errores, "\n".join(errores)


def test_integridad_evidencias_originales(notas):
    funciones = (
        extraer_edad,
        extraer_hba1c,
        extraer_vfg,
    )

    for nota in notas.values():
        original = nota.texto
        protegido = ocultar_datos_personales(original)

        for funcion in funciones:
            resultado = funcion(protegido)

            if resultado.evidencia:
                assert resultado.evidencia in original
                assert "[OCULTO]" not in resultado.evidencia

        assert nota.texto == original


def test_determinismo_numerico(notas):
    for nota in notas.values():
        texto = ocultar_datos_personales(nota.texto)

        for funcion in (
            extraer_edad,
            extraer_hba1c,
            extraer_vfg,
        ):
            assert funcion(texto) == funcion(texto)