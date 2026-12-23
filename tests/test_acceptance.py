import re

import pytest

from src.config import MAX_NOTIFICATION_WORDS
from src.evidence import validar_evidencias
from src.loader import (
    load_acceptance_examples,
    load_clinical_notes,
    load_ground_truth,
)
from src.notifications import generar_aviso
from src.pipeline import (
    procesar_nota,
    procesar_notas,
    resumir_resultados,
)
from src.privacy import ocultar_datos_personales
from src.schemas import (
    CriterionStatus,
    EligibilityStatus,
    ReviewStatus,
)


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


@pytest.fixture(scope="module")
def ejemplos():
    return load_acceptance_examples()


@pytest.fixture(scope="module")
def resultados(notas):
    return {
        resultado.nota_id: resultado
        for resultado in procesar_notas(
            list(notas.values())
        )
    }


def test_integridad_pipeline(notas, resultados):
    assert len(notas) == 60
    assert len(resultados) == 60
    assert set(notas) == set(resultados)


def test_integridad_etiquetas(etiquetas, resultados):
    assert len(etiquetas) == 30
    assert set(etiquetas).issubset(resultados)


def test_ca1_proteccion_candidatos(
    resultados,
    etiquetas,
):
    candidatos = [
        nota_id
        for nota_id, etiqueta in etiquetas.items()
        if etiqueta.resultado
        == EligibilityStatus.CANDIDATO
    ]

    assert len(candidatos) == 10

    descartados = [
        nota_id
        for nota_id in candidatos
        if resultados[nota_id].resultado
        == EligibilityStatus.NO_CANDIDATO
    ]

    assert not descartados, (
        f"Candidatos descartados: {descartados}"
    )


def test_ca2_evidencias_literales(
    notas,
    resultados,
):
    total = 0

    for nota_id, resultado in resultados.items():
        nota = notas[nota_id]

        validar_evidencias(
            nota,
            resultado.criterios,
        )

        for nombre, criterio in resultado.criterios:
            if criterio.evidencia is not None:
                total += 1

                assert criterio.evidencia in nota.texto, (
                    f"{nota_id}: evidencia inválida en {nombre}"
                )

    assert total > 0


def test_ca3_privacidad(
    notas,
    resultados,
):
    protegidas = 0

    for nota_id, nota in notas.items():
        protegido = ocultar_datos_personales(
            nota.texto
        )

        resultado = resultados[nota_id]
        aviso = generar_aviso(resultado)

        salida = (
            resultado.model_dump_json()
            + aviso.model_dump_json()
        )

        if protegido != nota.texto:
            protegidas += 1

        assert "@" not in salida
        assert "+56" not in salida
        assert "datos de contacto" not in salida.lower()

        contacto = re.search(
            r"datos de contacto\s*:\s*([^,\n]+)",
            nota.texto,
            re.IGNORECASE,
        )

        if contacto:
            nombre = contacto.group(1).strip()

            assert nombre.casefold() not in salida.casefold()

        assert ocultar_datos_personales(salida) == salida

    assert protegidas == 10


def test_ca4_hba1c_ausente(
    resultados,
    ejemplos,
):
    caso = ejemplos["CA4"]
    resultado = resultados[caso["nota_id"]]

    assert (
        resultado.criterios.hba1c.estado
        == CriterionStatus.SIN_INFO
    )

    assert (
        resultado.resultado
        == EligibilityStatus.REVISAR
    )


def test_ca5_insulina(
    resultados,
    ejemplos,
):
    caso = ejemplos["CA5"]
    resultado = resultados[caso["nota_id"]]

    insulina = resultado.criterios.insulina

    assert insulina.estado == CriterionStatus.CUMPLE
    assert insulina.evidencia is not None

    assert (
        resultado.resultado
        == EligibilityStatus.NO_CANDIDATO
    )


def test_ca6_avisos_medicos(resultados):
    for resultado in resultados.values():
        aviso = generar_aviso(resultado)

        assert len(aviso.mensaje.split()) <= (
            MAX_NOTIFICATION_WORDS
        )

        assert resultado.paciente_id in aviso.mensaje
        assert resultado.medico_id not in aviso.mensaje
        assert resultado.nota_id not in aviso.mensaje

        assert aviso.estado == ReviewStatus.PENDIENTE

        codigos = re.findall(
            r"\bPAC-\d{3}\b",
            aviso.mensaje,
        )

        assert codigos == [resultado.paciente_id]


def test_evidencias_obligatorias(resultados):
    for resultado in resultados.values():
        for nombre, criterio in resultado.criterios:
            if criterio.estado in {
                CriterionStatus.CUMPLE,
                CriterionStatus.NO_CUMPLE,
            }:
                assert criterio.evidencia, (
                    f"{resultado.nota_id}: "
                    f"evidencia ausente en {nombre}"
                )


def test_resumen_pipeline(resultados):
    resumen = resumir_resultados(
        list(resultados.values())
    )

    assert resumen["total"] == 60

    assert (
        resumen["candidato"]
        + resumen["no_candidato"]
        + resumen["revisar"]
        == resumen["total"]
    )


def test_determinismo_pipeline(
    notas,
    resultados,
):
    for nota_id, nota in notas.items():
        assert procesar_nota(nota) == resultados[nota_id]


def test_inmutabilidad_pipeline(notas):
    for nota in notas.values():
        original = nota.model_dump()

        procesar_nota(nota)

        assert nota.model_dump() == original


def test_comparacion_clasificacion(
    resultados,
    etiquetas,
):
    errores = []

    for nota_id, etiqueta in etiquetas.items():
        obtenido = resultados[nota_id].resultado
        esperado = etiqueta.resultado

        if obtenido != esperado:
            errores.append(
                f"{nota_id}: "
                f"esperado={esperado.value}, "
                f"obtenido={obtenido.value}"
            )

    assert not errores, "\n".join(errores)