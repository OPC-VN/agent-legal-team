import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest


REPO = Path(__file__).resolve().parents[1]
FIXTURES = REPO / "tests" / "fixtures"
SLOT = Path("01_LEGAL_STANDARDS/Legal_Source_Registry")
CATALOG = REPO / "skills" / "legal-sources" / "assets" / "source-catalog"


def run_registry(*args, repo=REPO):
    return subprocess.run(
        [sys.executable, "-B", "-m", "legal_team.registry", *map(str, args)],
        cwd=repo,
        capture_output=True,
        encoding="utf-8",
        timeout=15,
    )


def assert_success(result):
    assert result.returncode == 0, result.stderr


def first_source():
    return json.loads((FIXTURES / "sources.jsonl").read_text(encoding="utf-8").splitlines()[0])


@pytest.fixture
def station(scratch):
    root = scratch / "station"
    assert_success(run_registry("init", "--station", root))
    return root


def test_init_creates_empty_station_registry(scratch):
    result = run_registry("--station", scratch, "init")
    assert_success(result)
    for name in ("sources.jsonl", "relations.jsonl"):
        assert (scratch / SLOT / name).read_bytes() == b""
    assert "chưa có căn cứ đã kiểm" in result.stdout


def test_import_check_and_repeat_init_preserve_records(station):
    fixture = FIXTURES / "sources.jsonl"
    assert_success(run_registry("import", fixture, "--station", station))
    assert_success(run_registry("import", fixture, "--station", station))
    assert_success(run_registry("init", "--station", station))
    assert_success(run_registry("check", "--station", station))
    assert len((station / SLOT / "sources.jsonl").read_text(encoding="utf-8").splitlines()) == 2


@pytest.mark.parametrize(
    ("as_of", "expected"),
    [
        ("2023-12-31", "not_yet_effective"),
        ("2024-01-01", "in_force"),
        ("2024-07-31", "in_force"),
        ("2024-08-01", "superseded"),
    ],
)
def test_lookup_uses_as_of_and_replacement_date(station, as_of, expected):
    assert_success(run_registry("import", FIXTURES / "sources.jsonl", "--station", station))
    shutil.copyfile(FIXTURES / "relations.jsonl", station / SLOT / "relations.jsonl")
    result = run_registry("lookup", "synthetic-old", "--as-of", as_of, "--station", station)
    assert_success(result)
    row = json.loads(result.stdout)
    assert row["status"] == expected
    assert row["as_of"] == as_of
    assert row["is_citable"] is False


@pytest.mark.parametrize(("as_of", "status"), [("2024-12-31", "in_force"), ("2025-01-01", "expired")])
def test_effective_to_is_last_effective_day(station, as_of, status):
    assert_success(run_registry("import", FIXTURES / "sources.jsonl", "--station", station))
    result = run_registry("lookup", "synthetic-old", "--as-of", as_of, "--station", station)
    assert_success(result)
    assert json.loads(result.stdout)["status"] == status


@pytest.mark.parametrize(("authority", "citable"), [("official", True), ("secondary", False)])
def test_citable_requires_official_human_reviewed_source(station, authority, citable):
    row = dict(first_source(), authority=authority, verification_level="article_reviewed",
               verified_at="2024-05-01", reviewed_by="Synthetic reviewer", article_locator="Article X")
    (station / SLOT / "sources.jsonl").write_text(json.dumps(row), encoding="utf-8")
    result = run_registry("lookup", "synthetic-old", "--as-of", "2024-06-01", "--station", station)
    assert_success(result)
    assert json.loads(result.stdout)["is_citable"] is citable


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("source_class", "official_portal"),
        ("authority", "other"),
        ("verification_level", "verified"),
        ("effective_from", "2024-02-30"),
        ("official_url", "not-a-link"),
        ("verified_at", ""),
    ],
)
def test_check_rejects_invalid_source_row(station, field, value):
    row = dict(first_source(), **{field: value})
    (station / SLOT / "sources.jsonl").write_text(json.dumps(row), encoding="utf-8")
    result = run_registry("check", "--station", station)
    assert result.returncode != 0
    assert field in result.stderr


def test_check_rejects_company_policy_inside_repo(station):
    row = dict(first_source(), source_class="company_policy")
    (station / SLOT / "sources.jsonl").write_text(json.dumps(row), encoding="utf-8")
    result = run_registry("check", "--station", station)
    assert result.returncode != 0
    assert "company_policy" in result.stderr


def test_import_rejects_reviewed_row_without_writing_partial_batch(station, scratch):
    row = dict(first_source(), source_id="pretend-reviewed", verification_level="article_reviewed",
               verified_at="2024-06-01", reviewed_by="Synthetic reviewer", article_locator="Article X")
    source_file = scratch / "import.jsonl"
    source_file.write_text(
        json.dumps(first_source()) + "\n" + json.dumps(row) + "\n", encoding="utf-8"
    )
    result = run_registry("import", source_file, "--station", station)
    assert result.returncode != 0
    assert "article_reviewed" in result.stderr
    assert (station / SLOT / "sources.jsonl").read_bytes() == b""


def test_import_conflict_preserves_existing_source(station, scratch):
    assert_success(run_registry("import", FIXTURES / "sources.jsonl", "--station", station))
    sources = station / SLOT / "sources.jsonl"
    before = sources.read_bytes()
    source_file = scratch / "conflict.jsonl"
    source_file.write_text(json.dumps(dict(first_source(), title="Different title")), encoding="utf-8")
    result = run_registry("import", source_file, "--station", station)
    assert result.returncode != 0
    assert "synthetic-old" in result.stderr
    assert sources.read_bytes() == before


def test_standalone_clone_uses_local_workspace_without_opcos(scratch):
    clone = scratch / "clone"
    for folder in ("legal_team", "scripts"):
        shutil.copytree(REPO / folder, clone / folder, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copyfile(REPO / "workspace.station.json", clone / "workspace.station.json")
    subprocess.run(["git", "init", "-q"], cwd=clone, check=True, timeout=15)
    assert_success(run_registry("init", repo=clone))
    assert (clone / "workspaces" / SLOT / "sources.jsonl").is_file()
    assert_success(run_registry("import", FIXTURES / "sources.jsonl", repo=clone))
    assert_success(run_registry("check", repo=clone))

    external = scratch / "external-station"
    assert_success(run_registry("init", "--station", external, repo=clone))
    row = dict(first_source(), source_class="company_policy")
    (external / SLOT / "sources.jsonl").write_text(json.dumps(row), encoding="utf-8")
    assert_success(run_registry("check", "--station", external, repo=clone))


def test_copy_without_git_uses_station_variable(scratch, monkeypatch):
    copy = scratch / "copy"
    for folder in ("legal_team", "scripts"):
        shutil.copytree(REPO / folder, copy / folder, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copyfile(REPO / "workspace.station.json", copy / "workspace.station.json")
    target = scratch / "env-station"
    monkeypatch.setenv("WS_AGENT_LEGAL_TEAM", str(target))
    assert_success(run_registry("init", repo=copy))
    assert (target / SLOT / "sources.jsonl").is_file()
    assert not (copy / "workspaces").exists()


def test_catalog_ships_lookup_places_only_and_fixture_imports(station):
    portals = json.loads((CATALOG / "lookup-places.json").read_text(encoding="utf-8"))
    portal_urls = {portal["url"] for portal in portals if portal["authority"] == "official"}
    assert {"https://vbpl.moj.gov.vn/", "https://congbao.chinhphu.vn/"} <= portal_urls
    # FR7.2: repo không kèm dòng văn bản chưa có người đối chiếu nguồn chính thức.
    assert not list(CATALOG.glob("*.jsonl"))
    fixture = FIXTURES / "sources.jsonl"
    assert_success(run_registry("check", fixture))
    assert_success(run_registry("import", fixture, "--station", station))


def test_standalone_file_check_accepts_only_non_policy_rows(scratch):
    checkout = scratch / "checkout"
    for folder in ("legal_team", "scripts"):
        shutil.copytree(REPO / folder, checkout / folder, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copyfile(REPO / "workspace.station.json", checkout / "workspace.station.json")
    source_file = scratch / "policy.jsonl"
    source_file.write_text(json.dumps(dict(first_source(), source_class="company_policy")), encoding="utf-8")
    result = run_registry("check", source_file, repo=checkout)
    assert result.returncode != 0
    assert "company_policy" in result.stderr


def test_check_rejects_supersede_after_replacement_expired(station):
    rows = [json.loads(line) for line in (FIXTURES / "sources.jsonl").read_text(encoding="utf-8").splitlines()]
    for row in rows:
        if row["source_id"] == "synthetic-new":
            row["effective_to"] = "2024-07-31"
    slot = station / SLOT
    (slot / "sources.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    shutil.copyfile(FIXTURES / "relations.jsonl", slot / "relations.jsonl")
    result = run_registry("check", "--station", station)
    assert result.returncode != 0
    assert "hết hiệu lực" in result.stderr


def test_lookup_places_catalog_rows_carry_required_labels():
    portals = json.loads((CATALOG / "lookup-places.json").read_text(encoding="utf-8"))
    assert portals
    for portal in portals:
        assert portal["source_class"] in {"binding_law", "practice", "sample"}
        assert portal["authority"] in {"official", "secondary"}
        assert portal["verification_level"] == "metadata_only"
        assert "verified_at" in portal
        assert portal["url"].startswith("https://")
