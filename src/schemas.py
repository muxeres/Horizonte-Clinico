from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, model_validator

from src.config import MAX_NOTIFICATION_WORDS, STUDY_ID


class BaseSchema(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        validate_assignment=True,
    )


class CriterionStatus(StrEnum):
    CUMPLE = "cumple"
    NO_CUMPLE = "no_cumple"
    SIN_INFO = "sin_info"
    NO_APLICA = "no_aplica"


class EligibilityStatus(StrEnum):
    CANDIDATO = "candidato"
    NO_CANDIDATO = "no_candidato"
    REVISAR = "revisar"


class ReviewStatus(StrEnum):
    PENDIENTE = "pendiente"
    VISTO = "visto"
    ACEPTADO = "aceptado"
    DESCARTADO = "descartado"


class ClinicalNote(BaseSchema):
    nota_id: str = Field(pattern=r"^NOTA-\d{3}$")
    paciente_id: str = Field(pattern=r"^PAC-\d{3}$")
    tipo_identificador: int
    sexo_biologico_codigo: int
    medico_id: str = Field(pattern=r"^MED-\d{2}$")
    texto: str = Field(min_length=1, repr=False)


class CriterionResult(BaseSchema):
    estado: CriterionStatus
    evidencia: str | None = None

    @model_validator(mode="after")
    def validate_evidence(self) -> "CriterionResult":
        if self.estado in {
            CriterionStatus.CUMPLE,
            CriterionStatus.NO_CUMPLE,
        }:
            if not self.evidencia or not self.evidencia.strip():
                raise ValueError(
                    "El criterio evaluado requiere evidencia textual."
                )

        return self


class ClinicalCriteria(BaseSchema):
    edad: CriterionResult
    diagnostico: CriterionResult
    hba1c: CriterionResult
    embarazo: CriterionResult
    renal: CriterionResult
    insulina: CriterionResult
    otro_estudio: CriterionResult


class ScreeningResult(BaseSchema):
    estudio_id: str = STUDY_ID
    nota_id: str
    paciente_id: str
    medico_id: str
    criterios: ClinicalCriteria
    resultado: EligibilityStatus


class GroundTruth(BaseSchema):
    nota_id: str
    resultado: EligibilityStatus
    edad: CriterionStatus
    diagnostico: CriterionStatus
    hba1c: CriterionStatus
    embarazo: CriterionStatus
    renal: CriterionStatus
    insulina: CriterionStatus
    otro_estudio: CriterionStatus


class MedicalNotification(BaseSchema):
    paciente_id: str = Field(pattern=r"^PAC-\d{3}$")
    medico_id: str
    mensaje: str = Field(min_length=1)
    estado: ReviewStatus = ReviewStatus.PENDIENTE

    @model_validator(mode="after")
    def validate_word_count(self) -> "MedicalNotification":
        if len(self.mensaje.split()) > MAX_NOTIFICATION_WORDS:
            raise ValueError(
                f"El aviso supera las {MAX_NOTIFICATION_WORDS} palabras."
            )

        return self