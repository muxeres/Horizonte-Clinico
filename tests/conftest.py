from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from platform import python_version

import pytest


BASE_DIR = Path(__file__).resolve().parents[1]
DOCS_DIR = BASE_DIR / "docs"
REPORT_DIR = DOCS_DIR / "pruebas"
VERIFICATION_FILE = DOCS_DIR / "verificacion.md"

RESULTADOS = defaultdict(dict)
ERRORES_COLECCION = []


def pytest_sessionstart(session):
    RESULTADOS.clear()
    ERRORES_COLECCION.clear()


def pytest_collectreport(report):
    if report.failed:
        ERRORES_COLECCION.append(
            Path(report.nodeid).name
        )


def pytest_runtest_logreport(report):
    archivo = Path(report.nodeid.split("::")[0]).stem

    nombre = report.nodeid.split("::")[-1]
    nombre = nombre.split("[")[0]

    registro = RESULTADOS[archivo].setdefault(
        report.nodeid,
        {
            "nombre": nombre,
            "estado": "PENDIENTE",
            "duracion": 0.0,
        },
    )

    registro["duracion"] += report.duration

    if report.failed:
        registro["estado"] = "FALLÓ"

    elif report.skipped:
        if registro["estado"] != "FALLÓ":
            registro["estado"] = "OMITIDA"

    elif report.when == "call":
        if registro["estado"] == "PENDIENTE":
            registro["estado"] = "APROBADA"


def calcular_resumen(pruebas):
    conteo = Counter(
        prueba["estado"]
        for prueba in pruebas.values()
    )

    total = len(pruebas)

    return {
        "total": total,
        "aprobadas": conteo["APROBADA"],
        "fallidas": conteo["FALLÓ"],
        "omitidas": conteo["OMITIDA"],
        "pendientes": conteo["PENDIENTE"],
        "porcentaje": (
            conteo["APROBADA"] / total * 100
            if total
            else 0.0
        ),
        "duracion": sum(
            prueba["duracion"]
            for prueba in pruebas.values()
        ),
    }


def guardar_informe_individual(
    archivo,
    pruebas,
    resumen,
    fecha,
):
    ruta = REPORT_DIR / f"{archivo}.md"

    with ruta.open("a", encoding="utf-8") as informe:
        if informe.tell() == 0:
            informe.write(
                f"# Verificación técnica de {archivo}\n\n"
            )

        informe.write(f"\n## Ejecución del {fecha}\n\n")

        informe.write(
            f"- Python: {python_version()}\n"
            f"- Pytest: {pytest.__version__}\n"
            f"- Archivo: `tests/{archivo}.py`\n\n"
        )

        informe.write(
            "| Nº | Prueba | Estado | Duración (s) |\n"
            "|---:|---|---|---:|\n"
        )

        for indice, prueba in enumerate(
            pruebas.values(),
            start=1,
        ):
            informe.write(
                f"| {indice} "
                f"| `{prueba['nombre']}` "
                f"| {prueba['estado']} "
                f"| {prueba['duracion']:.6f} |\n"
            )

        informe.write(
            "\n### Resumen de resultados\n\n"
            "| Indicador | Resultado |\n"
            "|---|---:|\n"
            f"| Total | {resumen['total']} |\n"
            f"| Aprobadas | {resumen['aprobadas']} |\n"
            f"| Fallidas | {resumen['fallidas']} |\n"
            f"| Omitidas | {resumen['omitidas']} |\n"
            f"| Pendientes | {resumen['pendientes']} |\n"
            f"| Aprobación | {resumen['porcentaje']:.2f} % |\n"
            f"| Duración acumulada | "
            f"{resumen['duracion']:.6f} s |\n\n"
            "---\n\n"
        )


def guardar_informe_consolidado(
    resumenes,
    fecha,
    exitstatus,
):
    with VERIFICATION_FILE.open(
        "a",
        encoding="utf-8",
    ) as informe:
        if informe.tell() == 0:
            informe.write(
                "# Horizonte Clínico — Verificación técnica\n\n"
            )

        informe.write(
            f"\n### Ejecución del {fecha}\n\n"
        )

        informe.write(
            f"- Python: {python_version()}\n"
            f"- Pytest: {pytest.__version__}\n"
            f"- Código de salida: {int(exitstatus)}\n\n"
        )

        informe.write(
            "| Módulo | Total | Aprobadas | Fallidas "
            "| Omitidas | Pendientes | Aprobación "
            "| Duración (s) |\n"
            "|---|---:|---:|---:|---:|---:|---:|---:|\n"
        )

        for archivo, resumen in resumenes.items():
            informe.write(
                f"| [{archivo}](pruebas/{archivo}.md) "
                f"| {resumen['total']} "
                f"| {resumen['aprobadas']} "
                f"| {resumen['fallidas']} "
                f"| {resumen['omitidas']} "
                f"| {resumen['pendientes']} "
                f"| {resumen['porcentaje']:.2f} % "
                f"| {resumen['duracion']:.6f} |\n"
            )

        total = sum(
            r["total"] for r in resumenes.values()
        )

        aprobadas = sum(
            r["aprobadas"] for r in resumenes.values()
        )

        fallidas = sum(
            r["fallidas"] for r in resumenes.values()
        )

        omitidas = sum(
            r["omitidas"] for r in resumenes.values()
        )

        pendientes = sum(
            r["pendientes"] for r in resumenes.values()
        )

        duracion = sum(
            r["duracion"] for r in resumenes.values()
        )

        porcentaje = (
            aprobadas / total * 100
            if total
            else 0.0
        )

        informe.write(
            f"| **Total** "
            f"| **{total}** "
            f"| **{aprobadas}** "
            f"| **{fallidas}** "
            f"| **{omitidas}** "
            f"| **{pendientes}** "
            f"| **{porcentaje:.2f} %** "
            f"| **{duracion:.6f}** |\n\n"
        )

        if ERRORES_COLECCION:
            informe.write(
                "**Errores de recolección de pruebas**\n\n"
            )

            for archivo in ERRORES_COLECCION:
                informe.write(f"- `{archivo}`\n")

            informe.write("\n")

        if exitstatus == 0 and total > 0:
            informe.write(
                "**Conclusión:** ejecución finalizada "
                "sin fallos de pruebas.\n\n"
            )

        elif total == 0:
            informe.write(
                "**Conclusión:** no se ejecutaron pruebas.\n\n"
            )

        else:
            informe.write(
                "**Conclusión:** ejecución con incidencias "
                "que requieren revisión técnica.\n\n"
            )

        informe.write("---\n\n")


def pytest_sessionfinish(session, exitstatus):
    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    fecha = datetime.now(timezone.utc).strftime(
        "%Y-%m-%d %H:%M:%S UTC"
    )

    resumenes = {}

    for archivo, pruebas in RESULTADOS.items():
        resumen = calcular_resumen(pruebas)

        resumenes[archivo] = resumen

        guardar_informe_individual(
            archivo,
            pruebas,
            resumen,
            fecha,
        )

    guardar_informe_consolidado(
        resumenes,
        fecha,
        exitstatus,
    )