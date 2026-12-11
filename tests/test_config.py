import pytest

from heritage_agents.config import make_client


def test_make_client_reads_env(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("LLM_API_KEY", "test_api_key")
    monkeypatch.setenv("LLM_BASE_URL", "https://test_base_url")
    monkeypatch.setenv("LLM_MODEL", "test_model")
    client, model = make_client()
    assert client.api_key == "test_api_key"
    assert client.base_url == "https://test_base_url"
    assert model == "test_model"


@pytest.mark.parametrize(
    ("missing", "empty"),
    [
        (("LLM_BASE_URL",), ()),
        (("LLM_MODEL",), ()),
        (("LLM_API_KEY",), ()),
        (("LLM_BASE_URL", "LLM_MODEL"), ()),
        ((), ("LLM_API_KEY",)),
    ],
)
def test_make_client_rejects_missing_env(
    monkeypatch: pytest.MonkeyPatch, missing, empty
):
    monkeypatch.setattr("heritage_agents.config.load_dotenv", lambda: None)
    for name in ("LLM_BASE_URL", "LLM_MODEL", "LLM_API_KEY"):
        monkeypatch.setenv(name, "test")
    for name in missing:
        monkeypatch.delenv(name)
    for name in empty:
        monkeypatch.setenv(name, "")

    expected = ", ".join((*missing, *empty))
    with pytest.raises(ValueError) as error:
        make_client()
    assert str(error.value) == f"Missing {expected} (see .env.example)"
