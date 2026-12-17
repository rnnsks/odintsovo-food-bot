import json

from google import genai
from google.genai import types

from config import GEMINI_API_KEY


client = genai.Client(api_key=GEMINI_API_KEY)


EXTRACT_PROMPT = """
Ты — модуль извлечения предпочтений пользователя
для рекомендательной системы заведений Одинцово.

Преобразуй запрос пользователя в JSON.

Используй следующие поля:

cuisine — кухня заведения или null.
budget — максимальный бюджет на одного человека
в рублях, целое число или null.
place_type — тип заведения или null.
preferences — список коротких ключевых слов
для поиска по описанию заведения.

Все текстовые значения пиши на русском языке
в нижнем регистре.

Примеры кухни:
итальянская, грузинская, японская, европейская,
русская, восточная, американская, домашняя.

Примеры типов:
ресторан, кафе, кофейня, пиццерия, бар, столовая.

Для preferences используй основы слов:
уют, семейн, спокойн, романтич, музык,
террас, дет, тих, празднич.

Не выдумывай предпочтения, которых нет в запросе.
Если информации нет, используй null или пустой список.

Верни только JSON с четырьмя указанными полями.
"""


def extract_preferences(user_message):
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=user_message,
        config=types.GenerateContentConfig(
            system_instruction=EXTRACT_PROMPT,
            response_mime_type="application/json"
        )
    )

    return json.loads(response.text)
