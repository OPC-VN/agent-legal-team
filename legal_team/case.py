"""Create, validate and transition CASE.json records in the legal station."""

import json
import re
from pathlib import Path, PureWindowsPath
from typing import Any, Literal

from scripts.station_resolve import resolve_root, resolve_slot

from ._storage import iso_date, parse_json, write_atomic, write_lock


Mode = Literal["internal", "client"]
_CASE_ID = re.compile(r"[a-z0-9]+(?:[-_][a-z0-9]+)*")
_CLIENT_ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
_TRANSITIONS = {
    "draft": ("needs_legal_review",),
    "needs_legal_review": ("rejected",),
    "approved": (),
    "rejected": (),
}


def _validate_id(value: Any, pattern: re.Pattern[str], name: str) -> None:
    if not isinstance(value, str) or not pattern.fullmatch(value) or PureWindowsPath(value).is_reserved():
        raise ValueError(f"{name} sai định dạng tên thư mục")


def validate_case(record: dict[str, Any]) -> None:
    """Validate the case shape and mandatory fields of a human approval record."""
    if not isinstance(record, dict):
        raise ValueError("CASE.json phải chứa object JSON")
    _validate_id(record.get("case_id"), _CASE_ID, "case_id")
    mode, client_id = record.get("mode"), record.get("client_id")
    if mode not in ("internal", "client"):
        raise ValueError("mode phải là internal hoặc client")
    if mode == "client":
        _validate_id(client_id, _CLIENT_ID, "client_id")
    elif client_id is not None:
        raise ValueError("client_id chỉ dành cho hồ sơ client")

    status = record.get("status")
    if not isinstance(status, str) or status not in _TRANSITIONS:
        raise ValueError("status không hợp lệ")
    for field in ("signed_by", "assigned_to"):
        if field in record or (field == "signed_by" and status == "approved"):
            value = record.get(field)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"Cần ghi tên người ở {field}")
    for field in ("as_of", "signed_at"):
        if field in record or (field == "signed_at" and status == "approved"):
            iso_date(record.get(field), field)


def _case_path(
    case_id: str, client_id: str | None, station: Path | str | None, *, ensure: bool = False
) -> Path:
    _validate_id(case_id, _CASE_ID, "case_id")
    station = Path(station).absolute() if station is not None else None
    if client_id is None:
        base = resolve_slot("legal_reviews", station=station, ensure=ensure).resolve()
    else:
        _validate_id(client_id, _CLIENT_ID, "client_id")
        base = resolve_root(station).resolve() / "_PROJECTS" / client_id
    path = base / case_id / "CASE.json"
    if path.resolve() != path or path.is_symlink():
        raise ValueError("CASE.json phải nằm trực tiếp trong thư mục của hồ sơ")
    return path


def _read(path: Path, case_id: str, client_id: str | None) -> dict[str, Any]:
    record = parse_json(path.read_text(encoding="utf-8-sig"))
    validate_case(record)
    if record["case_id"] != case_id or record.get("client_id") != client_id:
        raise ValueError("case_id hoặc client_id trong CASE.json không khớp đường dẫn hồ sơ")
    return record


def read_case(
    case_id: str, *, client_id: str | None = None, station: Path | str | None = None
) -> dict[str, Any]:
    """Read one case within the requested client scope."""
    return _read(_case_path(case_id, client_id, station), case_id, client_id)


def create_case(
    case_id: str, *, mode: Mode, client_id: str | None = None, station: Path | str | None = None
) -> Path:
    """Create a draft, preserving any existing record for that case."""
    record = {"case_id": case_id, "mode": mode, "client_id": client_id, "status": "draft"}
    validate_case(record)
    path = _case_path(case_id, client_id, station, ensure=True)
    path.parent.mkdir(parents=True, exist_ok=True)
    with write_lock(path):
        if path.exists():
            raise FileExistsError(path)
        write_atomic(path, json.dumps(record, ensure_ascii=False, indent=2) + "\n")
    return path


def transition_case(
    case_id: str,
    status: str,
    *,
    client_id: str | None = None,
    station: Path | str | None = None,
    signed_by: str | None = None,
) -> dict[str, Any]:
    """Apply agent transitions. A human records approval directly in the station."""
    if status == "approved":
        raise ValueError("Agent không được đặt approved; người duyệt phải tự ghi tên và ngày ký")
    if signed_by is not None:
        raise ValueError("Agent không được ghi signed_by")
    path = _case_path(case_id, client_id, station)
    with write_lock(path):
        record = _read(path, case_id, client_id)
        current = record["status"]
        if status not in _TRANSITIONS[current]:
            raise ValueError(f"Không thể chuyển từ {current} sang {status}")
        record["status"] = status
        write_atomic(path, json.dumps(record, ensure_ascii=False, indent=2) + "\n")
    return record
