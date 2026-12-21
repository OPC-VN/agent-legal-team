import json
from pathlib import Path

from scripts.station_resolve import resolve_slot


REPO = Path(__file__).resolve().parents[1]
SLOTS = {
    "legal_standards": "01_LEGAL_STANDARDS",
    "source_registry": "01_LEGAL_STANDARDS/Legal_Source_Registry",
    "source_snapshots": "01_LEGAL_STANDARDS/Legal_Source_Snapshots",
    "playbooks": "01_LEGAL_STANDARDS/Review_Playbooks",
    "legal_documents": "02_LEGAL_DOCUMENTS",
    "legal_reviews": "03_LEGAL_REVIEWS",
    "legal_opinions": "03_LEGAL_REVIEWS/Legal_Opinions",
    "regulatory_watch": "03_LEGAL_REVIEWS/Regulatory_Watch",
    "meetings": "99_MEETING_NOTES/Legal_Briefings",
    "state": ".station",
}


def test_station_manifest_uses_new_repo_identity() -> None:
    manifest = json.loads((REPO / "workspace.station.json").read_text(encoding="utf-8"))
    assert manifest["version"] == 2
    assert manifest["repo_key"] == "agent-legal-team"
    assert manifest["station_env"] == "WS_AGENT_LEGAL_TEAM"
    assert manifest["area_id"] == "legal_workspace"
    assert manifest["station_kind"] == "department"
    assert manifest["clients"] is True
    assert manifest["legacy_envs"] == []
    assert manifest["slots"] == {name: {"path": path} for name, path in SLOTS.items()}


def test_resolver_routes_every_declared_slot(scratch):
    for name, path in SLOTS.items():
        assert resolve_slot(name, station=scratch, ensure=True) == scratch / path
        assert (scratch / path).is_dir()
    assert resolve_slot("legal_reviews", client="example-a", station=scratch, ensure=True) == (
        scratch / "_PROJECTS" / "example-a" / "03_LEGAL_REVIEWS"
    )
