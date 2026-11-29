import os

from dotenv import load_dotenv

load_dotenv()


DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", 3306)),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", "123456"),
    "database": os.getenv("DB_NAME", "chat_bi"),
    "charset": "utf8mb4"
}

LLM_CONFIG = {
    "api_key": os.getenv("API_KEY"),
    "base_url": os.getenv("BASE_URL"),
    "model": os.getenv("LLM_MODEL"),
    "temperature": 0.1,
    "max_tokens": int(os.getenv("LLM_MAX_TOKENS", 1000))
}