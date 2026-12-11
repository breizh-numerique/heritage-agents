import heritage_agents


def test_version_exists():
    assert hasattr(heritage_agents, "__version__")
