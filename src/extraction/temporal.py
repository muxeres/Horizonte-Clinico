from calendar import monthrange
from dataclasses import dataclass
from datetime import date

from dateutil.relativedelta import relativedelta

from src import config as cfg
from src.extraction import patterns as p
from src.schemas import CriterionStatus


@dataclass(frozen=True, slots=True)
class IntervaloTemporal:
    inicio: date
    fin: date
    evidencia: str

    def __post_init__(self):
        if self.inicio > self.fin:
            raise ValueError("Intervalo temporal inválido.")


def convertir_cantidad(valor: str) -> int | None:
    valor = valor.strip().lower()

    if valor.isdigit():
        return int(valor)

    return p.NUMEROS_TEXTO.get(valor)


def interpretar_fecha(
    texto: str,
) -> IntervaloTemporal | None:
    for patron in (
        p.FECHA_ISO,
        p.FECHA_NUMERICA,
        p.FECHA_TEXTUAL,
    ):
        coincidencia = patron.search(texto)

        if not coincidencia:
            continue

        grupos = coincidencia.groupdict()

        try:
            anio = int(grupos["anio"])
            mes_original = grupos["mes"].lower()

            mes = (
                int(mes_original)
                if mes_original.isdigit()
                else p.MESES.get(mes_original)
            )

            if mes is None:
                return None

            if grupos.get("dia"):
                dia = int(grupos["dia"])
                inicio = fin = date(anio, mes, dia)

            else:
                inicio = date(anio, mes, 1)
                fin = date(
                    anio,
                    mes,
                    monthrange(anio, mes)[1],
                )

            return IntervaloTemporal(
                inicio=inicio,
                fin=fin,
                evidencia=coincidencia.group(),
            )

        except (ValueError, OverflowError):
            return None

    coincidencia = p.ANIO.search(texto)

    if coincidencia:
        anio = int(coincidencia.group("anio"))

        return IntervaloTemporal(
            inicio=date(anio, 1, 1),
            fin=date(anio, 12, 31),
            evidencia=coincidencia.group(),
        )

    return None


def interpretar_duracion(
    texto: str,
    referencia: date = cfg.REFERENCE_DATE,
) -> IntervaloTemporal | None:
    coincidencia = (
        p.TIEMPO_RELATIVO.search(texto)
        or p.DURACION.search(texto)
    )

    if not coincidencia:
        return None

    cantidad = convertir_cantidad(
        coincidencia.group("cantidad")
    )

    if cantidad is None:
        return None

    unidad = coincidencia.group("unidad").lower()

    try:
        if unidad.startswith("año"):
            diferencia = relativedelta(years=cantidad)

        elif unidad.startswith("mes"):
            diferencia = relativedelta(months=cantidad)

        elif unidad.startswith("semana"):
            diferencia = relativedelta(weeks=cantidad)

        elif unidad.startswith(("día", "dia")):
            diferencia = relativedelta(days=cantidad)

        else:
            return None

        fecha = referencia - diferencia

    except (ValueError, OverflowError):
        return None

    return IntervaloTemporal(
        inicio=fecha,
        fin=fecha,
        evidencia=coincidencia.group(),
    )


def extraer_intervalo(
    texto: str,
    referencia: date = cfg.REFERENCE_DATE,
) -> IntervaloTemporal | None:
    intervalo = interpretar_fecha(texto)

    if intervalo is not None:
        return intervalo

    return interpretar_duracion(texto, referencia)


def evaluar_antiguedad_diagnostico(
    intervalo: IntervaloTemporal | None,
    referencia: date = cfg.REFERENCE_DATE,
) -> CriterionStatus:
    if intervalo is None:
        return CriterionStatus.SIN_INFO

    if intervalo.inicio > referencia:
        return CriterionStatus.SIN_INFO

    limite = referencia - relativedelta(
        years=cfg.MIN_DIAGNOSIS_YEARS
    )

    if intervalo.fin <= limite:
        return CriterionStatus.CUMPLE

    if intervalo.inicio > limite:
        return CriterionStatus.NO_CUMPLE

    return CriterionStatus.SIN_INFO


def evaluar_participacion_reciente(
    intervalo: IntervaloTemporal | None,
    referencia: date = cfg.REFERENCE_DATE,
) -> CriterionStatus:
    if intervalo is None:
        return CriterionStatus.SIN_INFO

    if intervalo.inicio > referencia:
        return CriterionStatus.SIN_INFO

    limite = referencia - relativedelta(
        months=cfg.OTHER_STUDY_MONTHS
    )

    if intervalo.fin < limite:
        return CriterionStatus.NO_CUMPLE

    if (
        intervalo.inicio >= limite
        and intervalo.fin <= referencia
    ):
        return CriterionStatus.CUMPLE

    return CriterionStatus.SIN_INFO