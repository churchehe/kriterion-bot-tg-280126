start_welcome: "Добро пожаловать! Введите имя автора или студии, которую хотите оценить."
language_change: "Сменить язык"
cancel: "Отмена"
banned_message: "Вы заблокированы и больше не можете оставлять оценки."
studio_found: "Найдена студия:\nID: {id}\nКороткое имя: {short_name}\nНазвание: {name}\nСредняя оценка: {avg}/5"
multiple_studios: "Найдено несколько студий. Выберите одну:"
select_studio: "Выбрать {name}"
no_studio_found: "Студия не найдена. Попробуйте более точный запрос."
already_rated: "Вы уже оставляли оценку этой студии."
rating_instruction: |
  1 — катастрофически плохо, практически непригодно
  2 — серьёзные проблемы, печать возможна только с большими усилиями
  3 — средний уровень, приемлемо с оговорками
  4 — хорошо, выше среднего, приятно работать
  5 — выдающееся качество в данной категории
criterion: "Критерий {num}/{total}"
current_rating: "Текущая оценка: {val}"
confirm: "Подтвердить"
skip: "Пропустить"
verification_prompt: |
  Обязательная верификация печати
  Укажите хотя бы одну прямую ссылку на фотографию напечатанной модели или готового проекта.
  Примеры рабочих ссылок:
  • https://t.me/+N4zuK3JG_10zNzVi (ваше сообщение в чате)
  • https://youtu.be/ваш_видео (YouTube)
  • https://i.imgur.com/ваш_фото.jpg (Imgur)
  • https://www.pinterest.com/pin/ваш_пин/ (Pinterest)
  • https://www.artstation.com/artwork/ваш_арт (ArtStation)
  • https://www.instagram.com/p/ваш_пост/ (Instagram)
  • https://ваш-сайт.com/model-photo.jpg (ваш сайт)
  Можно указать несколько ссылок — через пробел или с новой строки.
  Без прямой ссылки на фото оценка сохранена не будет.
rating_saved: "Оценка успешно сохранена."
rating_canceled: "Оценка отменена."
error: "Произошла ошибка. Попробуйте снова."
ban_usage: "/ban <user_id>"
ignore_usage: "/ignore <user_id>"
user_banned: "Пользователь {id} заблокирован."
user_ignored: "Оценки пользователя {id} теперь игнорируются."
user_unbanned: "Пользователь {id} разблокирован."
user_unignored: "Оценки пользователя {id} больше не игнорируются."
not_admin: "Вы не администратор."
deep_link_start: "Начинаем оценку студии {name}"
rate_limit: "Вы достигли суточного лимита оценок (5 оценок в день)."
rate_limit_reset: "Повторите попытку завтра."
rate_limit_reset_in: "Повторите попытку через {time}."
rate_limit_remaining: "Осталось {count} попыток оценки."
# ru.yaml
model_quality_title: "Model quality (общее качество модели)"
model_quality_description: "Итоговое впечатление от модели как продукта для печати."

technical_quality_title: "Technical quality (техническое качество)"
technical_quality_description: "Чистота геометрии, отсутствие ошибок, правильная толщина стенок."

support_friendly_title: "Support Friendly (дружественность к поддержкам)"
support_friendly_description: "Насколько легко ставятся и снимаются поддержки."

post_processing_title: "Post-processing (удобство постобработки)"
post_processing_description: "Лёгкость шлифовки, склейки, зачистки."

paint_friendly_title: "Paint Friendly (удобство покраски)"
paint_friendly_description: "Гладкость поверхностей, удобство грунтовки и краски."

originality_creativity_title: "Originality and creativity (оригинальность и креативность)"
originality_creativity_description: "Новизна идеи, художественная ценность."

matching_description_title: "Matching the description/expectations (соответствие описанию)"
matching_description_description: "Насколько модель соответствует превью и описанию."

printability_title: "Printability (надёжность / печатаемость)"
printability_description: "Стабильность печати на разных принтерах и материалах."

file_quality_title: "File quality (качество файла)"
file_quality_description: "Чистота STL/OBJ, совместимость со слайсерами."

material_time_efficiency_title: "Material & Time efficiency (эффективность по материалу и времени)"
material_time_efficiency_description: "Расход пластика и время печати."

scale_ability_title: "Scale-ability (масштабируемость)"
scale_ability_description: "Поведение при уменьшении/увеличении размера."