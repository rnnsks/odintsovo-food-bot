
import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")

if not BOT_TOKEN:
    raise RuntimeError("Не указан BOT_TOKEN в файле .env")
import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not BOT_TOKEN:
    raise RuntimeError("Не указан BOT_TOKEN в файле .env")

if not GEMINI_API_KEY:
    raise RuntimeError("Не указан GEMINI_API_KEY в файле .env")