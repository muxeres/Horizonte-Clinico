import re

import pytest

from pydantic import ValidationError

from src.config import MAX_NOTIFICATION_WORDS
from src.notifications import generar_aviso
from src.pipeline import procesar_notas
from src.privacy import ocultar_datos_personales
from src.schemas import (
    MedicalNotification,
    ReviewStatus,
)


@pytest.fixture(scope="module")
def resultados():
    return procesar_notas()


def test_total_notificaciones(resultados):
    avisos = [
        generar_aviso(resultado)
        for resultado in resultados
    ]

    assert len(avisos) == 60


def test_limite_palabras(resultados):
    for resultado in resultados:
        aviso = generar_aviso(resultado)

        assert (
            len(aviso.mensaje.split())
            <= MAX_NOTIFICATION_WORDS
        )


def test_codigo_paciente(resultados):
    for resultado in resultados:
        aviso = generar_aviso(resultado)

        identificadores = re.findall(
            r"\bPAC-\d{3}\b",
            aviso.mensaje,
        )

        assert identificadores == [
            resultado.paciente_id
        ]


def test_medico_asignado(resultados):
    for resultado in resultados:
        aviso = generar_aviso(resultado)

        assert aviso.medico_id == resultado.medico_id


def test_privacidad_notificaciones(resultados):
    for resultado in resultados:
        aviso = generar_aviso(resultado)

        mensaje = aviso.mensaje

        assert "@" not in mensaje
        assert "+56" not in mensaje
        assert "[OCULTO]" not in mensaje
        assert resultado.medico_id not in mensaje
        assert resultado.nota_id not in mensaje

        assert (
            ocultar_datos_personales(mensaje)
            == mensaje
        )


def test_estado_inicial(resultados):
    for resultado in resultados:
        aviso = generar_aviso(resultado)

        assert aviso.estado == ReviewStatus.PENDIENTE


def test_contenido_obligatorio(resultados):
    for resultado in resultados:
        mensaje = generar_aviso(resultado).mensaje

        assert "Inclusiones cumplidas" in mensaje
        assert "Datos pendientes" in mensaje
        assert "Exclusiones ausentes" in mensaje


def test_rechazo_mensaje_extenso():
    with pytest.raises(ValidationError):
        MedicalNotification(
            paciente_id="PAC-001",
            medico_id="MED-01",
            mensaje="palabra " * 61,
        )


def test_aceptacion_limite_exacto():
    aviso = MedicalNotification(
        paciente_id="PAC-001",
        medico_id="MED-01",
        mensaje="palabra " * 60,
    )

    assert len(aviso.mensaje.split()) == 60


def test_rechazo_identificador_invalido():
    with pytest.raises(ValidationError):
        MedicalNotification(
            paciente_id="IDENTIFICADOR-INVALIDO",
            medico_id="MED-01",
            mensaje="Mensaje de prueba",
        )


def test_determinismo_notificaciones(resultados):
    for resultado in resultados:
        primero = generar_aviso(resultado)
        segundo = generar_aviso(resultado)

        assert primero == segundo


def test_estados_revision():
    estados = {
        estado.value
        for estado in ReviewStatus
    }

    assert estados == {
        "pendiente",
        "visto",
        "aceptado",
        "descartado",
    }