from src.privacy import ocultar_datos_personales
from src.schemas import (
    ClinicalCriteria,
    ClinicalNote,
    CriterionStatus,
)


def evidencia_literal(
    evidencia: str,
    texto_original: str,
) -> bool:
    return bool(
        evidencia.strip()
        and evidencia in texto_original
    )


def evidencia_segura(
    evidencia: str,
    texto_protegido: str,
) -> bool:
    return (
        evidencia in texto_protegido
        and "[OCULTO]" not in evidencia
        and ocultar_datos_personales(evidencia)
        == evidencia
    )


def validar_evidencias(
    nota: ClinicalNote,
    criterios: ClinicalCriteria,
) -> None:
    protegido = ocultar_datos_personales(
        nota.texto
    )

    for nombre, criterio in criterios:
        evidencia = criterio.evidencia

        if evidencia is None:
            if criterio.estado in {
                CriterionStatus.CUMPLE,
                CriterionStatus.NO_CUMPLE,
            }:
                raise ValueError(
                    f"{nota.nota_id}: "
                    f"evidencia ausente en {nombre}."
                )

            continue

        if not evidencia_literal(
            evidencia,
            nota.texto,
        ):
            raise ValueError(
                f"{nota.nota_id}: "
                f"evidencia no literal en {nombre}."
            )

        if not evidencia_segura(
            evidencia,
            protegido,
        ):
            raise ValueError(
                f"{nota.nota_id}: "
                f"evidencia no segura en {nombre}."
            )


def contar_evidencias(
    criterios: ClinicalCriteria,
) -> int:
    return sum(
        criterio.evidencia is not None
        for _, criterio in criterios
    )