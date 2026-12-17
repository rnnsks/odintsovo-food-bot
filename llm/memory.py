from google.genai import types

histories = {}

MAX_MESSAGES = 20


def get_history(user_id):
    return histories.get(user_id, []).copy()


def add_message(user_id, role, text):

    if user_id not in histories:
        histories[user_id] = []

    message = types.Content(
        role=role,
        parts=[
            types.Part.from_text(text=text)
        ]
    )

    histories[user_id].append(message)

    histories[user_id] = histories[user_id][-MAX_MESSAGES:]


def clear_history(user_id):
    histories.pop(user_id, None)