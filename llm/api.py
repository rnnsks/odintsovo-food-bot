import time
import logging

from google import genai
from google.genai import errors

from config import GEMINI_API_KEY


client = genai.Client(
    api_key=GEMINI_API_KEY
)

MODEL_NAME = "gemini-3.5-flash-lite"

MAX_ATTEMPTS = 3

RETRY_CODES = {500, 502, 503, 504}


def generate_response(contents, config):

    for attempt in range(1, MAX_ATTEMPTS + 1):

        try:

            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=contents,
                config=config
            )

            return response

        except errors.APIError as error:

            code = getattr(error, "code", None)

            if code not in RETRY_CODES:
                raise

            if attempt == MAX_ATTEMPTS:
                logging.error(
                    "Gemini недоступен после всех попыток"
                )
                raise

            delay = 2 ** attempt

            logging.warning(
                f"Ошибка Gemini {code}. "
                f"Попытка {attempt}/{MAX_ATTEMPTS}. "
                f"Повтор через {delay} сек."
            )

            time.sleep(delay)
            