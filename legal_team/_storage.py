"""Local JSON parsing and writes shared by station records."""

import json
import re
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any


def iso_date(value: str, field: str) -> date:
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValueError(f"{field} phải theo mẫu YYYY-MM-DD")
    try:
        return date.fromisoformat(value)
    except ValueError as error:
        raise ValueError(f"{field} không phải ngày hợp lệ") from error


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    row = {}
    for key, value in pairs:
        if key in row:
            raise ValueError(f"khóa JSON bị trùng: {key}")
        row[key] = value
    return row


def _invalid_constant(value: str) -> None:
    raise ValueError(f"hằng JSON không hợp lệ: {value}")


def parse_json(text: str) -> Any:
    return json.loads(text, object_pairs_hook=_unique_object, parse_constant=_invalid_constant)


def write_atomic(path: Path, text: str) -> None:
    pending = None
    try:
        with NamedTemporaryFile(
            mode="w", dir=path.parent, encoding="utf-8", newline="\n", delete=False
        ) as stream:
            pending = Path(stream.name)
            stream.write(text)
        pending.replace(path)
    finally:
        if pending is not None:
            pending.unlink(missing_ok=True)


@contextmanager
def write_lock(path: Path) -> Iterator[None]:
    """Serialize local writers. A busy record can be retried without changing it."""
    lock = path.with_name(f".{path.name}.lock")
    try:
        lock.mkdir()
    except FileExistsError as error:
        raise ValueError(f"Đang có khóa ghi cho {path.name}; kiểm tra rồi thử lại") from error
    try:
        yield
    finally:
        lock.rmdir()
