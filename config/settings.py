
import os
from pathlib import Path
from dotenv import load_dotenv

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables
load_dotenv(BASE_DIR / ".env")


class Settings:

    # Groq configuration
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    GROQ_MODEL = os.getenv(
        "GROQ_MODEL",
        "openai/gpt-oss-20b"
    )

    # OpenAQ configuration
    OPENAQ_API_KEY = os.getenv("OPENAQ_API_KEY")
    OPENAQ_BASE_URL = os.getenv(
        "OPENAQ_BASE_URL",
        "https://api.openaq.org/v3"
    )

    # Database configuration
    DATABASE_URL = os.getenv(
        "DATABASE_URL",
        "sqlite:///./airquality.db"
    )


settings = Settings()
