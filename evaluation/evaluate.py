import json
from time import perf_counter

import pandas as pd

from evaluation.baseline import ejecutar_baseline
from evaluation.metrics import (
    calcular_metricas,
    evaluar_por_criterio,
    generar_matriz_confusion,
    generar_reporte_clasificacion,
)
from src.config import RESULTS_DIR
from src.loader import (
    load_clinical_notes,
    load_ground_truth,
)
from src.pipeline import procesar_notas


def guardar_json(
    nombre: str,
    contenido: dict,
) -> None:
    ruta = RESULTS_DIR / nombre

    with ruta.open("w", encoding="utf-8") as archivo:
        json.dump(
            contenido,
            archivo,
            ensure_ascii=False,
            indent=4,
        )


def guardar_csv(
    nombre: str,
    dataframe: pd.DataFrame,
    incluir_indice: bool = False,
) -> None:
    dataframe.to_csv(
        RESULTS_DIR / nombre,
        index=incluir_indice,
        encoding="utf-8-sig",
    )


def generar_errores_criterios(
    resultados: dict,
    etiquetas: dict,
) -> pd.DataFrame:
    columnas = [
        "nota_id",
        "criterio",
        "esperado",
        "obtenido",
    ]

    errores = []

    for nota_id, etiqueta in etiquetas.items():
        resultado = resultados[nota_id]

        for nombre, criterio in resultado.criterios:
            esperado = getattr(etiqueta, nombre)

            if criterio.estado != esperado:
                errores.append(
                    {
                        "nota_id": nota_id,
                        "criterio": nombre,
                        "esperado": esperado.value,
                        "obtenido": criterio.estado.value,
                    }
                )

    return pd.DataFrame(
        errores,
        columns=columnas,
    )


def ejecutar_evaluacion() -> dict:
    RESULTS_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    notas = load_clinical_notes()

    inicio = perf_counter()

    resultados = {
        resultado.nota_id: resultado
        for resultado in procesar_notas(notas)
    }

    tiempo_asistente = perf_counter() - inicio

    inicio = perf_counter()

    baseline = ejecutar_baseline(notas)

    tiempo_baseline = perf_counter() - inicio

    etiquetas = {
        etiqueta.nota_id: etiqueta
        for etiqueta in load_ground_truth()
    }

    if len(etiquetas) != 30:
        raise ValueError(
            "Se esperaban 30 notas etiquetadas."
        )

    if not set(etiquetas).issubset(resultados):
        raise ValueError(
            "Existen etiquetas sin predicción."
        )

    registros = []

    for nota_id, etiqueta in etiquetas.items():
        esperado = etiqueta.resultado.value
        asistente = resultados[nota_id].resultado.value
        referencia = baseline[nota_id].value

        registros.append(
            {
                "nota_id": nota_id,
                "esperado": esperado,
                "asistente": asistente,
                "baseline": referencia,
                "acierto_asistente": esperado == asistente,
                "acierto_baseline": esperado == referencia,
            }
        )

    comparacion = pd.DataFrame(registros)

    reales = comparacion["esperado"].tolist()
    pred_asistente = comparacion["asistente"].tolist()
    pred_baseline = comparacion["baseline"].tolist()

    metricas_asistente = calcular_metricas(
        reales,
        pred_asistente,
    )

    metricas_baseline = calcular_metricas(
        reales,
        pred_baseline,
    )

    metricas_asistente["tiempo_total_60_notas"] = (
        tiempo_asistente
    )

    metricas_baseline["tiempo_total_60_notas"] = (
        tiempo_baseline
    )

    metricas_asistente["costo_api_por_nota_usd"] = 0.0
    metricas_baseline["costo_api_por_nota_usd"] = 0.0

    metricas = {
        "asistente": metricas_asistente,
        "baseline": metricas_baseline,
    }

    matriz_asistente = generar_matriz_confusion(
        reales,
        pred_asistente,
    )

    matriz_baseline = generar_matriz_confusion(
        reales,
        pred_baseline,
    )

    criterios = evaluar_por_criterio(
        resultados,
        etiquetas,
    )

    errores_criterios = generar_errores_criterios(
        resultados,
        etiquetas,
    )

    errores_asistente = comparacion[
        ~comparacion["acierto_asistente"]
    ].copy()

    errores_baseline = comparacion[
        ~comparacion["acierto_baseline"]
    ].copy()

    reporte = {
        "asistente": generar_reporte_clasificacion(
            reales,
            pred_asistente,
        ),
        "baseline": generar_reporte_clasificacion(
            reales,
            pred_baseline,
        ),
    }

    guardar_json("metricas.json", metricas)

    guardar_json(
        "reporte_clasificacion.json",
        reporte,
    )

    guardar_csv(
        "comparacion.csv",
        comparacion,
    )

    guardar_csv(
        "matriz_asistente.csv",
        matriz_asistente,
        incluir_indice=True,
    )

    guardar_csv(
        "matriz_baseline.csv",
        matriz_baseline,
        incluir_indice=True,
    )

    guardar_csv(
        "metricas_criterios.csv",
        criterios,
    )

    guardar_csv(
        "errores_asistente.csv",
        errores_asistente,
    )

    guardar_csv(
        "errores_baseline.csv",
        errores_baseline,
    )

    guardar_csv(
        "errores_criterios.csv",
        errores_criterios,
    )

    print("\nEVALUACIÓN DEL ESTUDIO EST-01\n")

    print(
        pd.DataFrame(metricas)
        .to_string()
    )

    print("\nRESULTADOS POR CRITERIO\n")
    print(criterios.to_string(index=False))

    print("\nMATRIZ DE CONFUSIÓN DEL ASISTENTE\n")
    print(matriz_asistente.to_string())

    print("\nMATRIZ DE CONFUSIÓN DEL BASELINE\n")
    print(matriz_baseline.to_string())

    print("\nDISCREPANCIAS DEL ASISTENTE\n")

    if errores_asistente.empty:
        print("Sin discrepancias de clasificación.")
    else:
        print(
            errores_asistente.to_string(index=False)
        )

    print("\nDISCREPANCIAS DEL BASELINE\n")

    print(
        errores_baseline.to_string(index=False)
    )

    print("\nDISCREPANCIAS POR CRITERIO\n")

    if errores_criterios.empty:
        print("Sin discrepancias por criterio.")
    else:
        print(
            errores_criterios.to_string(index=False)
        )

    return metricas


if __name__ == "__main__":
    ejecutar_evaluacion()