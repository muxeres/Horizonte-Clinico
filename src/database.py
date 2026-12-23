import os
from datetime import datetime, timezone
from functools import lru_cache

from dotenv import load_dotenv
from sqlalchemy import (
    Column,
    DateTime,
    Integer,
    MetaData,
    String,
    Table,
    UniqueConstraint,
    create_engine,
    select,
)
from sqlalchemy.exc import IntegrityError

from src.config import BASE_DIR, STUDY_ID
from src.schemas import ReviewStatus


load_dotenv(BASE_DIR / ".env")

metadata = MetaData()

revisiones = Table(
    "revisiones_medicas",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("estudio_id", String(30), nullable=False),
    Column("nota_id", String(30), nullable=False),
    Column("paciente_id", String(30), nullable=False),
    Column("medico_id", String(30), nullable=False),
    Column("estado", String(30), nullable=False),
    Column("secuencia", Integer, nullable=False),
    Column(
        "fecha",
        DateTime(timezone=True),
        nullable=False,
    ),
    UniqueConstraint(
        "estudio_id",
        "nota_id",
        "secuencia",
        name="uq_revision_secuencia",
    ),
)


@lru_cache(maxsize=1)
def obtener_motor():
    url = os.getenv("DATABASE_URL", "").strip()

    if url.startswith("postgres://"):
        url = url.replace(
            "postgres://",
            "postgresql+psycopg://",
            1,
        )

    elif url.startswith("postgresql://"):
        url = url.replace(
            "postgresql://",
            "postgresql+psycopg://",
            1,
        )

    if not url:
        if os.getenv("RENDER"):
            raise RuntimeError(
                "DATABASE_URL no está configurada."
            )

        ruta = BASE_DIR / "horizonte_clinico.db"
        url = f"sqlite:///{ruta.as_posix()}"

    return create_engine(
        url,
        pool_pre_ping=True,
    )


def inicializar_base_datos():
    metadata.create_all(obtener_motor())


def obtener_historial(
    nota_id: str | None = None,
) -> list[dict]:
    consulta = select(revisiones).where(
        revisiones.c.estudio_id == STUDY_ID
    )

    if nota_id:
        consulta = consulta.where(
            revisiones.c.nota_id == nota_id
        )

    consulta = consulta.order_by(
        revisiones.c.id.desc()
    )

    with obtener_motor().connect() as conexion:
        registros = conexion.execute(
            consulta
        ).mappings().all()

    return [dict(registro) for registro in registros]


def obtener_estados() -> dict[str, str]:
    estados = {}

    for registro in obtener_historial():
        estados.setdefault(
            registro["nota_id"],
            registro["estado"],
        )

    return estados


def obtener_estado(nota_id: str) -> str:
    historial = obtener_historial(nota_id)

    if not historial:
        return ReviewStatus.PENDIENTE.value

    return historial[0]["estado"]


def registrar_decision(
    nota_id: str,
    paciente_id: str,
    medico_id: str,
    estado: ReviewStatus,
) -> None:
    estado = ReviewStatus(estado)

    transiciones = {
        ReviewStatus.PENDIENTE: {
            ReviewStatus.VISTO,
        },
        ReviewStatus.VISTO: {
            ReviewStatus.ACEPTADO,
            ReviewStatus.DESCARTADO,
        },
        ReviewStatus.ACEPTADO: set(),
        ReviewStatus.DESCARTADO: set(),
    }

    try:
        with obtener_motor().begin() as conexion:
            consulta = (
                select(revisiones)
                .where(
                    revisiones.c.estudio_id == STUDY_ID,
                    revisiones.c.nota_id == nota_id,
                )
                .order_by(
                    revisiones.c.secuencia.desc()
                )
                .limit(1)
            )

            ultimo = conexion.execute(
                consulta
            ).mappings().first()

            actual = (
                ReviewStatus(ultimo["estado"])
                if ultimo
                else ReviewStatus.PENDIENTE
            )

            if ultimo and (
                ultimo["paciente_id"] != paciente_id
                or ultimo["medico_id"] != medico_id
            ):
                raise ValueError(
                    "La asignación médica no coincide."
                )

            if estado not in transiciones[actual]:
                raise ValueError(
                    "Transición de estado no permitida."
                )

            secuencia = (
                ultimo["secuencia"] + 1
                if ultimo
                else 1
            )

            conexion.execute(
                revisiones.insert().values(
                    estudio_id=STUDY_ID,
                    nota_id=nota_id,
                    paciente_id=paciente_id,
                    medico_id=medico_id,
                    estado=estado.value,
                    secuencia=secuencia,
                    fecha=datetime.now(timezone.utc),
                )
            )

    except IntegrityError:
        raise ValueError(
            "La revisión fue actualizada previamente."
        ) from None