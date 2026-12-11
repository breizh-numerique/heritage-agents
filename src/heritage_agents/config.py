"""Configure clients for OpenAI-compatible language model endpoints."""

import os

from dotenv import load_dotenv
from openai import OpenAI


def make_client() -> tuple[OpenAI, str]:
    """Create a client and return it with the configured model name.

    Load environment variables from a .env file, then read LLM_API_KEY,
    LLM_BASE_URL, and LLM_MODEL from the environment.

    Returns:
        A tuple containing the OpenAI client and model name.

    Raises:
        ValueError: If any required environment variable is missing or empty.
    """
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
