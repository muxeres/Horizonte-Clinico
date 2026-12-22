import json
from pathlib import Path

import pandas as pd
from pydantic import ValidationError

from src.config import (
    ACCEPTANCE_FILE,
    CATALOG_SEPARATOR,
    CLINICAL_NOTES_FILE,
    DATA_ENCODING,
    DATA_SEPARATOR,
    IDENTIFIER_CODES_FILE,
    LABELS_FILE,
    SEX_CODES_FILE,
)
from src.schemas import ClinicalNote, GroundTruth


def read_csv_file(
    path: Path,
    separator: str = DATA_SEPARATOR,
) -> pd.DataFrame:
    if not path.is_file():
        raise FileNotFoundError(
            f"No se encontró el archivo: {path.name}"
        )

    dataframe = pd.read_csv(
        path,
        sep=separator,
        encoding=DATA_ENCODING,
        dtype=str,
        keep_default_na=False,
    )

    if dataframe.empty:
        raise ValueError(
            f"El archivo {path.name} no contiene registros."
        )

    dataframe.columns = dataframe.columns.str.strip()

    return dataframe


def validate_columns(
    dataframe: pd.DataFrame,
    required_columns: set[str],
) -> None:
    missing_columns = required_columns - set(dataframe.columns)

    if missing_columns:
        raise ValueError(
            f"Columnas obligatorias ausentes: "
            f"{sorted(missing_columns)}"
        )


def validate_unique_ids(
    dataframe: pd.DataFrame,
    column: str,
) -> None:
    if dataframe[column].str.strip().eq("").any():
        raise ValueError(
            f"Existen identificadores vacíos en {column}."
        )

    if dataframe[column].duplicated().any():
        raise ValueError(
            f"Existen identificadores duplicados en {column}."
        )


def load_catalog(path: Path) -> dict[int, str]:
    dataframe = read_csv_file(
        path,
        separator=CATALOG_SEPARATOR,
    )

    validate_columns(dataframe, {"Código", "Valor"})
    validate_unique_ids(dataframe, "Código")

    codes = pd.to_numeric(
        dataframe["Código"],
        errors="raise",
    )

    if not pd.api.types.is_integer_dtype(codes):
        raise ValueError(
            f"Códigos no enteros en {path.name}."
        )

    if codes.duplicated().any():
        raise ValueError(
            f"Códigos duplicados en {path.name}."
        )

    if dataframe["Valor"].str.strip().eq("").any():
        raise ValueError(
            f"Valores vacíos en {path.name}."
        )

    return dict(zip(codes, dataframe["Valor"], strict=True))


def load_clinical_notes(
    path: Path = CLINICAL_NOTES_FILE,
) -> list[ClinicalNote]:
    dataframe = read_csv_file(path)

    validate_columns(
        dataframe,
        set(ClinicalNote.model_fields),
    )

    validate_unique_ids(dataframe, "nota_id")

    sex_codes = load_catalog(SEX_CODES_FILE)
    identifier_codes = load_catalog(IDENTIFIER_CODES_FILE)

    notes: list[ClinicalNote] = []

    for index, record in enumerate(
        dataframe.to_dict(orient="records"),
        start=2,
    ):
        try:
            note = ClinicalNote.model_validate(record)
        except ValidationError:
            raise ValueError(
                f"Nota clínica inválida en la fila {index}."
            ) from None

        if not note.texto.strip():
            raise ValueError(
                f"Texto clínico vacío en la fila {index}."
            )

        if note.sexo_biologico_codigo not in sex_codes:
            raise ValueError(
                f"Código de sexo biológico inválido "
                f"en la fila {index}."
            )

        if note.tipo_identificador not in identifier_codes:
            raise ValueError(
                f"Tipo de identificador inválido "
                f"en la fila {index}."
            )

        notes.append(note)

    return notes


def load_ground_truth(
    path: Path = LABELS_FILE,
) -> list[GroundTruth]:
    dataframe = read_csv_file(path)

    validate_columns(
        dataframe,
        set(GroundTruth.model_fields),
    )

    validate_unique_ids(dataframe, "nota_id")

    labels: list[GroundTruth] = []

    for index, record in enumerate(
        dataframe.to_dict(orient="records"),
        start=2,
    ):
        try:
            label = GroundTruth.model_validate(record)
        except ValidationError:
            raise ValueError(
                f"Etiqueta inválida en la fila {index}."
            ) from None

        labels.append(label)

    return labels


def load_acceptance_examples(
    path: Path = ACCEPTANCE_FILE,
) -> dict:
    if not path.is_file():
        raise FileNotFoundError(
            f"No se encontró el archivo: {path.name}"
        )

    with path.open(
        mode="r",
        encoding=DATA_ENCODING,
    ) as file:
        examples = json.load(file)

    if not isinstance(examples, dict):
        raise ValueError(
            "El archivo de aceptación debe contener un objeto JSON."
        )

    return examples