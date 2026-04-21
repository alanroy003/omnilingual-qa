# src/utils.py
import yaml
import os
from dotenv import load_dotenv
from langdetect import detect, LangDetectException

load_dotenv()

# ── Config loader ─────────────────────────────────────────────────────────────
def load_config(path: str = "config.yaml") -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

# ── Language detection ────────────────────────────────────────────────────────
LANG_MAP = {
    "en": "English",
    "ml": "Malayalam",
    "ta": "Tamil",
    "hi": "Hindi",
    "de": "German",
}

def detect_language(text: str) -> str:
    """
    Returns ISO 639-1 language code.
    Falls back to 'en' if detection fails.
    """
    try:
        code = detect(text)
        return code if code in LANG_MAP else "en"
    except LangDetectException:
        return "en"

def get_language_name(code: str) -> str:
    return LANG_MAP.get(code, "Unknown")

# ── Environment helpers ───────────────────────────────────────────────────────
def get_env(key: str, default: str = "") -> str:
    val = os.getenv(key, default)
    if not val:
        raise EnvironmentError(
            f"Missing required environment variable: {key}\n"
            f"Add it to your .env file."
        )
    return val

def get_env_optional(key: str, default: str = "") -> str:
    return os.getenv(key, default)