# File: models.py
from dataclasses import dataclass
from decimal import Decimal
from typing import List, Optional

@dataclass(frozen=True)
class Criterion:
    field: str
    title: str
    description: str

CRITERIA: List[Criterion] = [
    Criterion('model_quality', 'Model quality (общее качество модели)', 'Итоговое впечатление от модели как продукта для печати.'),
    Criterion('technical_quality', 'Technical quality (техническое качество)', 'Чистота геометрии, отсутствие ошибок, правильная толщина стенок.'),
    Criterion('support_friendly', 'Support Friendly (дружественность к поддержкам)', 'Насколько легко ставятся и снимаются поддержки.'),
    Criterion('post_processing', 'Post-processing (удобство постобработки)', 'Лёгкость шлифовки, склейки, зачистки.'),
    Criterion('paint_friendly', 'Paint Friendly (удобство покраски)', 'Гладкость поверхностей, удобство грунтовки и краски.'),
    Criterion('originality_creativity', 'Originality and creativity (оригинальность и креативность)', 'Новизна идеи, художественная ценность.'),
    Criterion('matching_description', 'Matching the description/expectations (соответствие описанию)', 'Насколько модель соответствует превью и описанию.'),
    Criterion('printability', 'Printability (надёжность / печатаемость)', 'Стабильность печати на разных принтерах и материалах.'),
    Criterion('file_quality', 'File quality (качество файла)', 'Чистота STL/OBJ, совместимость со слайсерами.'),
    Criterion('material_time_efficiency', 'Material & Time efficiency (эффективность по материалу и времени)', 'Расход пластика и время печати.'),
    Criterion('scale_ability', 'Scale-ability (масштабируемость)', 'Поведение при уменьшении/увеличении размера.'),
]

MIN_RATING = 1
MAX_RATING = 5
