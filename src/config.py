from datetime import date
from pathlib import Path
from typing import Final


BASE_DIR: Final = Path(__file__).resolve().parents[1]

DATA_DIR: Final = BASE_DIR / "data"
RAW_DIR: Final = DATA_DIR / "raw"
PROCESSED_DIR: Final = DATA_DIR / "processed"
RESULTS_DIR: Final = BASE_DIR / "results"
CATALOG_DIR: Final = RAW_DIR / "codigos_n231"

CLINICAL_NOTES_FILE: Final = RAW_DIR / "notas_clinicas.csv"
LABELS_FILE: Final = RAW_DIR / "etiquetas.csv"
CRITERIA_FILE: Final = RAW_DIR / "criterios_EST-01.md"
ACCEPTANCE_FILE: Final = RAW_DIR / "ejemplos_aceptacion.json"

SEX_CODES_FILE: Final = CATALOG_DIR / "sexo_biologico_v1.0.0.csv"
IDENTIFIER_CODES_FILE: Final = CATALOG_DIR / "tipo_identificador_v1.0.0.csv"

STUDY_ID: Final = "EST-01"
REFERENCE_DATE: Final = date(2026, 12, 16)
DIAGNOSIS_CODE: Final = "E11"

MIN_AGE: Final = 40
MAX_AGE: Final = 75
MIN_DIAGNOSIS_YEARS: Final = 1

MIN_HBA1C: Final = 7.5
MAX_HBA1C: Final = 10.0

SEVERE_RENAL_THRESHOLD: Final = 30
PREGNANCY_MAX_AGE: Final = 50
OTHER_STUDY_MONTHS: Final = 6

MAX_NOTIFICATION_WORDS: Final = 60

DATA_ENCODING: Final = "utf-8-sig"
DATA_SEPARATOR: Final = ","
CATALOG_SEPARATOR: Final = ";"