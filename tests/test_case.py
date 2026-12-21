import importlib
import json
from pathlib import Path

import pytest


FIXTURE = Path(__file__).parent / "fixtures" / "CASE.json"


@pytest.fixture
def case_module():
    return importlib.import_module("legal_team.case")


def fixture_case():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def test_client_case_requires_client_identity(case_module, scratch):
    with pytest.raises(ValueError, match="client_id"):
        case_module.create_case("202612_sample", mode="client", station=scratch)


def test_agent_cannot_approve_even_with_signer(case_module, scratch):
    path = case_module.create_case(station=scratch, **{
        key: value for key, value in fixture_case().items() if key != "status"
    })
    case_module.transition_case("202612_sample", "needs_legal_review", station=scratch, client_id="example-a")
    before = path.read_bytes()
    for signed_by in (None, "Synthetic reviewer"):
        with pytest.raises(ValueError, match="approved"):
            case_module.transition_case(
                "202612_sample", "approved", station=scratch,
                client_id="example-a", signed_by=signed_by,
            )
    assert path.read_bytes() == before


def test_approved_case_must_record_signer_and_date(case_module):
    record = dict(fixture_case(), status="approved")
    with pytest.raises(ValueError, match="signed_by"):
        case_module.validate_case(record)
    with pytest.raises(ValueError, match="signed_at"):
        case_module.validate_case(dict(record, signed_by="Synthetic reviewer"))
    case_module.validate_case(dict(record, signed_by="Synthetic reviewer", signed_at="2026-12-01"))


def test_case_transitions_follow_review_order(case_module, scratch):
    case_module.create_case("202612_sample", mode="internal", station=scratch)
    with pytest.raises(ValueError, match="draft"):
        case_module.transition_case("202612_sample", "rejected", station=scratch)
    case_module.transition_case("202612_sample", "needs_legal_review", station=scratch)
    case_module.transition_case("202612_sample", "rejected", station=scratch)
    assert case_module.read_case("202612_sample", station=scratch)["status"] == "rejected"


def test_clients_are_separated_and_mismatched_records_are_rejected(case_module, scratch):
    case_id = "202612_sample"
    alice = case_module.create_case(case_id, mode="client", client_id="example-a", station=scratch)
    bob = case_module.create_case(case_id, mode="client", client_id="example-b", station=scratch)
    assert alice == scratch.resolve() / "_PROJECTS" / "example-a" / case_id / "CASE.json"
    assert bob == scratch.resolve() / "_PROJECTS" / "example-b" / case_id / "CASE.json"
    case_module.transition_case(case_id, "needs_legal_review", client_id="example-a", station=scratch)
    assert case_module.read_case(case_id, client_id="example-b", station=scratch)["status"] == "draft"
    with pytest.raises(ValueError, match="client_id"):
        case_module.read_case(case_id, client_id="../example-a", station=scratch)
    bob.write_bytes(alice.read_bytes())
    with pytest.raises(ValueError, match="client_id"):
        case_module.read_case(case_id, client_id="example-b", station=scratch)
