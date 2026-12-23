import pytest

from src.extraction import patterns as p


@pytest.mark.parametrize(
    "patron,texto",
    [
        (p.EDAD, "Paciente mujer de 58 años"),
        (p.EDAD_EXPLICITA, "Edad: 65"),
        (p.DIABETES_TIPO_2, "DM2"),
        (p.DIABETES_TIPO_2, "Diabetes mellitus tipo II"),
        (p.DIABETES_TIPO_2, "E11"),
        (p.DIABETES_TIPO_1, "DM1"),
        (p.HBA1C_VALOR, "HbA1c 8,4 %"),
        (p.HBA1C_VALOR, "Hemoglobina glicada 9.2%"),
        (p.VFG_VALOR, "VFG estimada 29 mL/min"),
        (p.VFG_VALOR, "eGFR 72 mL/min"),
        (p.INSULINA, "Insulina glargina"),
        (p.NEGACION, "No usa insulina"),
        (p.INCERTIDUMBRE, "Se desconoce el tratamiento"),
        (p.ANTECEDENTE_FAMILIAR, "Madre con diabetes"),
        (p.FUTURO, "Se considerará iniciar insulina"),
        (p.EMBARAZO, "Cursa embarazo de 12 semanas"),
        (p.ESTUDIO_CLINICO, "Participa en un ensayo clínico"),
        (p.FECHA_TEXTUAL, "abril de 2020"),
        (p.FECHA_ISO, "2020-04-15"),
        (p.FECHA_NUMERICA, "15/04/2020"),
        (p.TIEMPO_RELATIVO, "hace tres años"),
        (p.DURACION, "18 meses"),
    ],
    ids=[
        "edad_paciente",
        "edad_explicita",
        "diabetes_dm2",
        "diabetes_tipo_ii",
        "diabetes_cie10",
        "diabetes_dm1",
        "hba1c_coma",
        "hba1c_punto",
        "vfg_estimada",
        "egfr",
        "insulina_glargina",
        "negacion",
        "incertidumbre",
        "antecedente_familiar",
        "tratamiento_futuro",
        "embarazo",
        "estudio_clinico",
        "fecha_textual",
        "fecha_iso",
        "fecha_numerica",
        "tiempo_relativo",
        "duracion_meses",
    ],
)
def test_reconocimiento_patrones(patron, texto):
    resultado = patron.search(texto)

    assert resultado is not None, (
        f"Patrón no reconocido: {texto}"
    )


def test_extraccion_edad():
    resultado = p.EDAD.search("Paciente mujer de 58 años")

    assert resultado is not None
    assert resultado.group("edad") == "58"


def test_extraccion_hba1c():
    resultado = p.HBA1C_VALOR.search("HbA1c 8,4 %")

    assert resultado is not None
    assert resultado.group("valor") == "8,4"
    assert resultado.group("unidad") == "%"


def test_extraccion_vfg():
    resultado = p.VFG_VALOR.search("VFG estimada 29 mL/min")

    assert resultado is not None
    assert resultado.group("valor") == "29"


def test_diferenciacion_diabetes_tipo_1():
    assert p.DIABETES_TIPO_2.search("DM1") is None


def test_diferenciacion_diabetes_tipo_2():
    assert p.DIABETES_TIPO_1.search("DM2") is None


def test_hba1c_sin_valor():
    assert p.HBA1C_VALOR.search("HbA1c pendiente") is None


def test_preservacion_decimal():
    texto = "HbA1c 8.4 %. Paciente estable."
    oraciones = p.SEPARADOR_ORACIONES.split(texto)

    assert "8.4" in oraciones[0]