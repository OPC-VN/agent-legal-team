from pathlib import Path
from tempfile import TemporaryDirectory

import pytest


REPO = Path(__file__).resolve().parents[1]


@pytest.fixture
def scratch():
    with TemporaryDirectory(prefix=".legal-test-", dir=REPO) as directory:
        yield Path(directory)


@pytest.fixture(autouse=True)
def standalone_environment(monkeypatch):
    for name in (
        "OPCOS_ROOT",
        "OPCOS_WORKSPACES",
        "WS_AGENT_LEGAL_TEAM",
        "WS_AGENT_LEGAL_TEAM__SLOT_SOURCE_REGISTRY",
        "WS_AGENT_LEGAL_TEAM__SLOT_LEGAL_REVIEWS",
    ):
        monkeypatch.delenv(name, raising=False)
