import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)


CLASES = [
    "candidato",
    "no_candidato",
    "revisar",
]


def calcular_metricas(
    reales: list[str],
    predicciones: list[str],
) -> dict:
    if not reales:
        raise ValueError(
            "No existen etiquetas de referencia."
        )

    if len(reales) != len(predicciones):
        raise ValueError(
            "Las cantidades de registros no coinciden."
        )

    desconocidos = (
        set(reales) | set(predicciones)
    ) - set(CLASES)

    if desconocidos:
        raise ValueError(
            f"Clasificaciones desconocidas: {desconocidos}"
        )

    descartes_incorrectos = sum(
        real == "candidato"
        and predicho == "no_candidato"
        for real, predicho in zip(
            reales,
            predicciones,
            strict=True,
        )
    )

    candidatos_reales = reales.count("candidato")

    candidatos_correctos = sum(
        real == "candidato"
        and predicho == "candidato"
        for real, predicho in zip(
            reales,
            predicciones,
            strict=True,
        )
    )

    candidatos_revision = sum(
        real == "candidato"
        and predicho == "revisar"
        for real, predicho in zip(
            reales,
            predicciones,
            strict=True,
        )
    )

    return {
        "total": len(reales),
        "accuracy": float(
            accuracy_score(reales, predicciones)
        ),
        "precision_macro": float(
            precision_score(
                reales,
                predicciones,
                labels=CLASES,
                average="macro",
                zero_division=0,
            )
        ),
        "recall_macro": float(
            recall_score(
                reales,
                predicciones,
                labels=CLASES,
                average="macro",
                zero_division=0,
            )
        ),
        "f1_macro": float(
            f1_score(
                reales,
                predicciones,
                labels=CLASES,
                average="macro",
                zero_division=0,
            )
        ),
        "candidatos_reales": candidatos_reales,
        "candidatos_correctos": candidatos_correctos,
        "candidatos_revision": candidatos_revision,
        "descartes_incorrectos": descartes_incorrectos,
        "tasa_revision": (
            predicciones.count("revisar") / len(reales)
        ),
        "cumple_ca1": (
            candidatos_reales == 10
            and descartes_incorrectos == 0
        ),
    }


def generar_matriz_confusion(
    reales: list[str],
    predicciones: list[str],
) -> pd.DataFrame:
    matriz = confusion_matrix(
        reales,
        predicciones,
        labels=CLASES,
    )

    return pd.DataFrame(
        matriz,
        index=pd.Index(CLASES, name="real"),
        columns=pd.Index(CLASES, name="prediccion"),
    )


def generar_reporte_clasificacion(
    reales: list[str],
    predicciones: list[str],
) -> dict:
    return classification_report(
        reales,
        predicciones,
        labels=CLASES,
        output_dict=True,
        zero_division=0,
    )


def evaluar_por_criterio(
    resultados: dict,
    etiquetas: dict,
) -> pd.DataFrame:
    criterios = (
        "edad",
        "diagnostico",
        "hba1c",
        "embarazo",
        "renal",
        "insulina",
        "otro_estudio",
    )

    registros = []

    for criterio in criterios:
        aciertos = 0

        for nota_id, etiqueta in etiquetas.items():
            esperado = getattr(
                etiqueta,
                criterio,
            )

            obtenido = getattr(
                resultados[nota_id].criterios,
                criterio,
            ).estado

            if esperado == obtenido:
                aciertos += 1

        total = len(etiquetas)

        registros.append(
            {
                "criterio": criterio,
                "total": total,
                "aciertos": aciertos,
                "errores": total - aciertos,
                "accuracy": (
                    aciertos / total if total else 0
                ),
            }
        )

    return pd.DataFrame(registros)