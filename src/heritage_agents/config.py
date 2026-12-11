import os

from dotenv import load_dotenv
from openai import OpenAI


def make_client() -> tuple[OpenAI, str]:
    load_dotenv()
    api_key = os.getenv("LLM_API_KEY")
    base_url = os.getenv("LLM_BASE_URL")
    model = os.getenv("LLM_MODEL")
    missing = [
        name
        for name, value in (
            ("LLM_BASE_URL", base_url),
            ("LLM_MODEL", model),
            ("LLM_API_KEY", api_key),
        )
        if not value
    ]
    if missing:
        raise ValueError(f"Missing {', '.join(missing)} (see .env.example)")
    client = OpenAI(api_key=api_key, base_url=base_url)
    return client, model
