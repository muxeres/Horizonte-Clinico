from collections import Counter

from src.eligibility import determinar_elegibilidad
from src.evidence import validar_evidencias
from src.extractor import extraer_criterios
from src.loader import load_clinical_notes
from src.notifications import generar_aviso
from src.schemas import (
    ClinicalNote,
    MedicalNotification,
    ScreeningResult,
)


def procesar_nota(
    nota: ClinicalNote,
) -> ScreeningResult:
    criterios = extraer_criterios(nota)

    validar_evidencias(
        nota,
        criterios,
    )

    resultado = determinar_elegibilidad(
        criterios
    )

    return ScreeningResult(
        nota_id=nota.nota_id,
        paciente_id=nota.paciente_id,
        medico_id=nota.medico_id,
        criterios=criterios,
        resultado=resultado,
    )


def procesar_notas(
    notas: list[ClinicalNote] | None = None,
) -> list[ScreeningResult]:
    if notas is None:
        notas = load_clinical_notes()

    return [
        procesar_nota(nota)
        for nota in notas
    ]


def generar_avisos(
    resultados: list[ScreeningResult],
) -> list[MedicalNotification]:
    return [
        generar_aviso(resultado)
        for resultado in resultados
    ]


def resumir_resultados(
    resultados: list[ScreeningResult],
) -> dict[str, int]:
    conteo = Counter(
        resultado.resultado.value
        for resultado in resultados
    )

    return {
        "total": len(resultados),
        "candidato": conteo["candidato"],
        "no_candidato": conteo["no_candidato"],
        "revisar": conteo["revisar"],
    }


def ejecutar_pipeline():
    resultados = procesar_notas()
    avisos = generar_avisos(resultados)

    return {
        "resultados": resultados,
        "avisos": avisos,
        "resumen": resumir_resultados(resultados),
    }


if __name__ == "__main__":
    pipeline = ejecutar_pipeline()

    for clave, valor in pipeline["resumen"].items():
        print(f"{clave}: {valor}")