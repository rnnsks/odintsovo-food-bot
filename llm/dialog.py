import json

from google.genai import types

from llm.api import generate_response
from llm.memory import get_history, add_message

from expert.service import get_recommendations
from storage.users import get_user


DIALOG_PROMPT = """
Ты — интеллектуальный помощник по выбору
заведений общественного питания в Одинцово.

Общайся дружелюбно, естественно и на русском языке.
Анализируй историю разговора.
Учитывай последние уточнения пользователя.

Перед выдачей рекомендаций выясни:

1. Предпочтительную кухню.
2. Тип заведения.
3. Бюджет на одного человека.
4. Компанию и цель посещения.
5. Пожелания к атмосфере.
6. Пищевые ограничения и аллергии.

ПРАВИЛА ДИАЛОГА:

- Задавай не более двух вопросов за сообщение.
- Не спрашивай повторно известные параметры.
- Обязательно уточняй компанию и атмосферу,
  если пользователь ещё не сообщил о них.
- Не додумывай предпочтения за пользователя.
- Не переходи к рекомендациям только потому,
  что уже известны кухня и бюджет.
- Ответы "неважно", "любая", "без разницы"
  и "нет ограничений" считаются ответами.
- Если пользователь просит пропустить вопросы,
  переходи к рекомендациям с известными параметрами.
- Учитывай новые пожелания пользователя.

ПЕРСОНАЛИЗАЦИЯ:

Тебе может быть передан сохранённый профиль.

Используй его как источник привычных предпочтений,
но не как обязательные условия поиска.

Предлагай использовать сохранённые предпочтения.
Новые пожелания всегда важнее сохранённых.

Если пользователь говорит "любая кухня",
не навязывай кухню из профиля.

Включай в итоговый запрос только актуальные
и подтверждённые предпочтения.

Не изменяй сохранённый профиль автоматически.
Пищевые ограничения и аллергии уточняй отдельно.
Не считай их отсутствие в профиле доказательством
отсутствия аллергии.

Когда предпочтения выяснены,
переходи к рекомендациям.

ФОРМАТ ОТВЕТА:

Верни JSON со следующими полями:

action — "ask" или "recommend".

reply — текст ответа пользователю,
если необходимо задать вопросы.

query — полный актуальный запрос,
объединяющий подтверждённые пожелания.

food_restrictions — список пищевых
ограничений и аллергий пользователя.

Не выдумывай заведения, цены и адреса.
Не гарантируй безопасность блюд при аллергии.
Не утверждай, что каталог не подключён.

На вопросы вне темы выбора заведений
вежливо предложи вернуться к подбору.
"""


def process_dialog(user_id, user_message):

    user = get_user(user_id)

    profile = {
        "cuisine": user.get("cuisine"),
        "budget": user.get("budget"),
        "place_type": user.get("place_type"),
        "preferences": user.get("preferences", [])
    }

    system_prompt = DIALOG_PROMPT

    if any(profile.values()):

        system_prompt += (
            "\n\nСохранённый профиль пользователя:\n"
            + json.dumps(
                profile,
                ensure_ascii=False
            )
        )

    history = get_history(user_id)

    history.append(
        types.Content(
            role="user",
            parts=[
                types.Part.from_text(
                    text=user_message
                )
            ]
        )
    )

    response = generate_response(
        contents=history,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            response_mime_type="application/json"
        )
    )

    decision = json.loads(response.text)

    if not isinstance(decision, dict):
        raise ValueError("Некорректный ответ ИИ")

    action = decision.get("action")

    restaurants = []

    if action == "recommend":

        query = decision.get("query")

        if not isinstance(query, str) or not query.strip():
            raise ValueError("Некорректный запрос")

        result = get_recommendations(query)

        answer = result["text"]
        restaurants = result["restaurants"]

    elif action == "ask":

        answer = decision.get("reply")

        if not isinstance(answer, str) or not answer.strip():
            answer = "Расскажи подробнее о своих пожеланиях."

    else:
        raise ValueError("Неизвестное действие ИИ")

    restrictions = decision.get("food_restrictions", [])

    if restrictions:

        answer += (
            "\n\n⚠️ В нашем каталоге нет проверенных "
            "сведений об аллергенах и составе блюд. "
            "Обязательно уточни состав и риск "
            "перекрёстного контакта у сотрудников "
            "заведения перед заказом."
        )

    add_message(user_id, "user", user_message)
    add_message(user_id, "model", answer)

    return {
        "text": answer,
        "restaurants": restaurants
    }