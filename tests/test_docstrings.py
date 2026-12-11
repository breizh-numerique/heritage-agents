import inspect

import heritage_agents
import heritage_agents.config


def test_public_package_docstrings():
    assert inspect.getdoc(heritage_agents)
    assert inspect.getdoc(heritage_agents.config)

    docstring = inspect.getdoc(heritage_agents.config.make_client)
    assert docstring
    for name in ("LLM_API_KEY", "LLM_BASE_URL", "LLM_MODEL", "ValueError"):
        assert name in docstring
