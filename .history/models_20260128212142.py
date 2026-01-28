# File: models.py
from dataclasses import dataclass
from typing import List

@dataclass(frozen=True)
class Criterion:
    field: str
    # title и description теперь будут браться из переводов по ключам
    title_key: str          # например: "model_quality_title"
    description_key: str    # например: "model_quality_description"


CRITERIA: List[Criterion] = [
    Criterion(
        field="model_quality",
        title_key="model_quality_title",
        description_key="model_quality_description"
    ),
    Criterion(
        field="technical_quality",
        title_key="technical_quality_title",
        description_key="technical_quality_description"
    ),
    Criterion(
        field="support_friendly",
        title_key="support_friendly_title",
        description_key="support_friendly_description"
    ),
    Criterion(
        field="post_processing",
        title_key="post_processing_title",
        description_key="post_processing_description"
    ),
    Criterion(
        field="paint_friendly",
        title_key="paint_friendly_title",
        description_key="paint_friendly_description"
    ),
    Criterion(
        field="originality_creativity",
        title_key="originality_creativity_title",
        description_key="originality_creativity_description"
    ),
    Criterion(
        field="matching_description",
        title_key="matching_description_title",
        description_key="matching_description_description"
    ),
    Criterion(
        field="printability",
        title_key="printability_title",
        description_key="printability_description"
    ),
    Criterion(
        field="file_quality",
        title_key="file_quality_title",
        description_key="file_quality_description"
    ),
    Criterion(
        field="material_time_efficiency",
        title_key="material_time_efficiency_title",
        description_key="material_time_efficiency_description"
    ),
    Criterion(
        field="scale_ability",
        title_key="scale_ability_title",
        description_key="scale_ability_description"
    ),
]

MIN_RATING = 1
MAX_RATING = 5
