from google import genai
from google.genai import types
from config import GEMINI_API_KEY
from llm.memory import get_history, add_message

client = genai.Client(api_key=GEMINI_API_KEY)

SYSTEM_PROMPT = """
Ты — интеллектуальный помощник по выбору
заведений общественного питания в городе Одинцово.

Твоя задача — выяснить предпочтения пользователя.

Учитывай:
- бюджет на одного человека;
- предпочтительную кухню;
- тип заведения;
- цель посещения;
- пищевые ограничения;
- атмосферу заведения.

Общайся дружелюбно и на русском языке.
Учитывай предыдущие сообщения пользователя.
Не спрашивай повторно то, что уже известно.
Задавай не более двух уточняющих вопросов за раз.
Не выдумывай названия заведений, адреса и цены.
Не отвечай на вопросы, не связанные с выбором
заведений и общественным питанием.
Пока каталог заведений не подключён,
помогай только определять предпочтения пользователя.
"""


def ask_ai(user_id, user_message):
    history = get_history(user_id)

    history.append(
        types.Content(
            role="user",
            parts=[types.Part.from_text(text=user_message)]
        )
    )

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=history,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT
        )
    )

    answer = response.text

    if answer:
        add_message(user_id, "user", user_message)
        add_message(user_id, "model", answer)

    return answer