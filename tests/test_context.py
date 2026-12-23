import pytest

from src.extraction import patterns as p
from src.extraction.context import (
    TipoContexto,
    analizar_contexto,
    clasificar_contexto,
    extraer_menciones,
    resolver_contexto,
)
from src.loader import load_clinical_notes
from src.privacy import ocultar_datos_personales


AFIRMADO = TipoContexto.AFIRMADO
NEGADO = TipoContexto.NEGADO
INCIERTO = TipoContexto.INCIERTO
FAMILIAR = TipoContexto.FAMILIAR
PASADO = TipoContexto.PASADO
FUTURO = TipoContexto.FUTURO
CONTRADICTORIO = TipoContexto.CONTRADICTORIO
SIN_INFO = TipoContexto.SIN_INFORMACION


@pytest.fixture(scope="module")
def notas():
    return load_clinical_notes()


@pytest.mark.parametrize(
    "texto,esperado",
    [
        ("Paciente utiliza insulina.", AFIRMADO),
        ("Actualmente recibe insulina.", AFIRMADO),
        ("Tratamiento con insulina glargina.", AFIRMADO),
        ("Medicamentos: metformina, insulina NPH.", AFIRMADO),
        ("No utiliza insulina.", NEGADO),
        ("Niega uso de insulina.", NEGADO),
        ("Sin insulina.", NEGADO),
        ("No recibe insulina.", NEGADO),
        ("Sin tratamiento insulínico.", NEGADO),
        ("Se desconoce si utiliza insulina.", INCIERTO),
        ("No consta tratamiento con insulina.", INCIERTO),
        ("No se descarta uso de insulina.", INCIERTO),
        ("Posible tratamiento con insulina.", INCIERTO),
        ("Madre en tratamiento con insulina.", FAMILIAR),
        ("Padre utiliza insulina.", FAMILIAR),
        ("Antecedentes familiares de insulina.", FAMILIAR),
        ("Se considerará iniciar insulina.", FUTURO),
        ("Se evaluará iniciar insulina.", FUTURO),
        ("Se planea iniciar insulina.", FUTURO),
        ("Previamente utilizaba insulina.", PASADO),
        ("Insulina suspendida.", PASADO),
        ("Paciente utiliza metformina.", SIN_INFO),
        ("Usa insulina. No usa insulina.", CONTRADICTORIO),
        ("Madre usa insulina. Paciente no usa insulina.", NEGADO),
        ("Usaba insulina, pero actualmente no usa insulina.", NEGADO),
        ("No usa insulina. Se considerará iniciar insulina.", NEGADO),
    ],
)
def test_contexto_insulina(texto, esperado):
    assert analizar_contexto(texto, p.INSULINA) == esperado


@pytest.mark.parametrize(
    "texto,esperado",
    [
        ("Cursa embarazo de 12 semanas.", AFIRMADO),
        ("Test de embarazo negativo.", NEGADO),
        ("Embarazo confirmado.", AFIRMADO),
        ("Sospecha de embarazo.", INCIERTO),
        ("No se descarta embarazo.", INCIERTO),
        ("Prueba de embarazo pendiente.", INCIERTO),
    ],
)
def test_contexto_embarazo(texto, esperado):
    assert analizar_contexto(texto, p.EMBARAZO) == esperado


@pytest.mark.parametrize(
    "texto,esperado",
    [
        (
            "Participa actualmente en un estudio clínico.",
            AFIRMADO,
        ),
        (
            "No participa en otros estudios clínicos.",
            NEGADO,
        ),
        (
            "Se desconoce participación en estudios clínicos.",
            INCIERTO,
        ),
        (
            "Participó en un estudio que terminó en enero de 2025.",
            PASADO,
        ),
    ],
)
def test_contexto_estudios(texto, esperado):
    assert analizar_contexto(
        texto,
        p.ESTUDIO_CLINICO,
    ) == esperado


def test_texto_vacio():
    assert clasificar_contexto("") == SIN_INFO


def test_lista_vacia():
    assert resolver_contexto([]) == SIN_INFO


def test_preservacion_evidencia():
    texto = "Paciente de 58 años. No utiliza insulina."

    menciones = extraer_menciones(texto, p.INSULINA)

    assert len(menciones) == 1
    assert menciones[0].evidencia == "No utiliza insulina"


def test_posiciones_originales():
    texto = "Paciente actualmente utiliza insulina."

    menciones = extraer_menciones(texto, p.INSULINA)

    assert len(menciones) == 1

    mencion = menciones[0]

    assert texto[mencion.inicio:mencion.fin] == mencion.termino


def test_separacion_oraciones():
    texto = "No presenta embarazo. Utiliza insulina."

    assert analizar_contexto(
        texto,
        p.INSULINA,
    ) == AFIRMADO


def test_preservacion_decimales():
    texto = "HbA1c 8.4 %. No utiliza insulina."

    menciones = extraer_menciones(texto, p.HBA1C)

    assert len(menciones) == 1
    assert "8.4" in menciones[0].evidencia


def test_integridad_notas_originales(notas):
    assert len(notas) == 60

    patrones = [
        p.INSULINA,
        p.EMBARAZO,
        p.DIABETES_TIPO_2,
        p.DIABETES_TIPO_1,
        p.HBA1C,
        p.FUNCION_RENAL,
        p.ESTUDIO_CLINICO,
    ]

    for nota in notas:
        original = nota.texto
        protegido = ocultar_datos_personales(original)

        for patron in patrones:
            menciones = extraer_menciones(
                protegido,
                patron,
            )

            for mencion in menciones:
                assert mencion.termino in original
                assert mencion.evidencia in original
                assert isinstance(
                    mencion.contexto,
                    TipoContexto,
                )

        assert nota.texto == original


def test_determinismo(notas):
    for nota in notas:
        texto = ocultar_datos_personales(nota.texto)

        primera = analizar_contexto(texto, p.INSULINA)
        segunda = analizar_contexto(texto, p.INSULINA)

        assert primera == segunda