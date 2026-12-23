import pytest

from src.extractor import extraer_criterios
from src.loader import load_clinical_notes, load_ground_truth
from src.schemas import ClinicalCriteria, CriterionStatus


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
def resultados(notas):
    return {
        nota_id: extraer_criterios(nota)
        for nota_id, nota in notas.items()
    }


def test_total_notas(resultados):
    assert len(resultados) == 60


def test_total_etiquetas(etiquetas):
    assert len(etiquetas) == 30


def test_integridad_referencial(notas, etiquetas):
    assert set(etiquetas).issubset(notas)


def test_estructura_resultados(resultados):
    for resultado in resultados.values():
        assert isinstance(resultado, ClinicalCriteria)
        assert len(resultado.model_dump()) == 7


def test_estados_validos(resultados):
    for resultado in resultados.values():
        for _, criterio in resultado:
            assert isinstance(
                criterio.estado,
                CriterionStatus,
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
def test_criterios_contra_etiquetas(
    campo,
    resultados,
    etiquetas,
):
    errores = []

    for nota_id, etiqueta in etiquetas.items():
        esperado = getattr(etiqueta, campo)
        obtenido = getattr(
            resultados[nota_id],
            campo,
        ).estado

        if obtenido != esperado:
            errores.append(
                f"{nota_id} | {campo} | "
                f"esperado={esperado.value} | "
                f"obtenido={obtenido.value}"
            )

    assert not errores, "\n".join(errores)


def test_evidencias_literales(notas, resultados):
    for nota_id, resultado in resultados.items():
        texto_original = notas[nota_id].texto

        for nombre, criterio in resultado:
            if criterio.evidencia is not None:
                assert criterio.evidencia in texto_original, (
                    f"Evidencia inválida en {nota_id}: {nombre}"
                )


def test_evidencia_obligatoria(resultados):
    for nota_id, resultado in resultados.items():
        for nombre, criterio in resultado:
            if criterio.estado in {
                CriterionStatus.CUMPLE,
                CriterionStatus.NO_CUMPLE,
            }:
                assert criterio.evidencia, (
                    f"Falta evidencia en {nota_id}: {nombre}"
                )


def test_privacidad_evidencias(resultados):
    for nota_id, resultado in resultados.items():
        for nombre, criterio in resultado:
            if criterio.evidencia:
                evidencia = criterio.evidencia.lower()

                assert "datos de contacto" not in evidencia
                assert "@" not in evidencia
                assert "+56" not in evidencia
                assert "[oculto]" not in evidencia


def test_ca4_hba1c_ausente(resultados):
    resultado = resultados["NOTA-025"]

    assert resultado.hba1c.estado == CriterionStatus.SIN_INFO
    assert resultado.hba1c.evidencia is None


def test_ca5_uso_insulina(resultados):
    resultado = resultados["NOTA-028"]

    assert resultado.insulina.estado == CriterionStatus.CUMPLE
    assert resultado.insulina.evidencia is not None
    assert "insulina" in resultado.insulina.evidencia.lower()


def test_negacion_insulina(notas, resultados):
    evaluadas = 0

    for nota_id, nota in notas.items():
        texto = nota.texto.lower()

        if "no usa insulina" in texto or "sin insulina" in texto:
            criterio = resultados[nota_id].insulina

            assert criterio.estado == CriterionStatus.NO_CUMPLE
            evaluadas += 1

    assert evaluadas > 0


def test_embarazo_no_aplica(notas, resultados):
    for nota_id, nota in notas.items():
        if nota.sexo_biologico_codigo == 1:
            criterio = resultados[nota_id].embarazo

            assert criterio.estado == CriterionStatus.NO_APLICA


def test_extraccion_determinista(notas, resultados):
    for nota_id, nota in notas.items():
        nueva_extraccion = extraer_criterios(nota)

        assert nueva_extraccion == resultados[nota_id]


def test_inmutabilidad_notas(notas):
    for nota in notas.values():
        original = nota.model_dump()

        extraer_criterios(nota)

        assert nota.model_dump() == original