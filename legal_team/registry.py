"""Initialize, validate, import and query the legal station's source registry."""

import argparse
import json
import re
import sys
from collections.abc import Iterator
from datetime import date
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from scripts.station_resolve import REPO, StationError, init_station, resolve_root, resolve_slot

from ._storage import iso_date, parse_json, write_atomic, write_lock


SOURCES = "sources.jsonl"
RELATIONS = "relations.jsonl"
_SCHEMA_PATH = Path(__file__).with_name("schemas") / "registry.schema.json"


def _schema() -> dict[str, Any]:
    return parse_json(_SCHEMA_PATH.read_text(encoding="utf-8"))["$defs"]


def _check_field(key: str, value: Any, rules: dict[str, Any]) -> None:
    if "enum" in rules and value not in rules["enum"]:
        raise ValueError(f"{key} có nhãn ngoài bộ cho phép")
    types = rules.get("type", ())
    if isinstance(types, str):
        types = (types,)
    if value is None and "null" in types:
        return
    if "string" in types and not isinstance(value, str):
        raise ValueError(f"{key} phải là chuỗi")
    if "minLength" in rules and len(value.strip()) < rules["minLength"]:
        raise ValueError(f"{key} không được rỗng")
    if "pattern" in rules and not re.search(rules["pattern"], value):
        raise ValueError(f"{key} sai định dạng")
    if rules.get("format") == "date":
        iso_date(value, key)
    elif rules.get("format") == "uri":
        try:
            url = urlsplit(value)
            if url.hostname and url.username is None and not any(c.isspace() for c in value):
                return
        except ValueError:
            pass
        raise ValueError(f"{key} phải là link HTTP(S) hợp lệ")


def _records(path: Path, schema: dict[str, Any]) -> Iterator[dict[str, Any]]:
    with path.open(encoding="utf-8-sig") as stream:
        for line_number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                row = parse_json(line)
                if not isinstance(row, dict):
                    raise ValueError("dòng phải là object JSON")
                missing = set(schema["required"]) - row.keys()
                unknown = row.keys() - schema["properties"].keys()
                if missing or unknown:
                    raise ValueError(f"trường thiếu: {sorted(missing)}, trường lạ: {sorted(unknown)}")
                for key, value in row.items():
                    _check_field(key, value, schema["properties"][key])
                yield row
            except (ValueError, RecursionError) as error:
                raise ValueError(f"{path.name}:{line_number}: {error}") from error


def _in_repo(path: Path) -> bool:
    return path.absolute().is_relative_to(REPO) or path.resolve().is_relative_to(REPO)


def _source_rows(
    path: Path, schema: dict[str, Any], *, importing: bool = False, allow_policy: bool = True
) -> dict[str, Any]:
    rows = {}
    in_repo = _in_repo(path)
    for row in _records(path, schema):
        source_id = row["source_id"]
        if source_id in rows:
            raise ValueError(f"{path.name}: trùng source_id {source_id}")
        if row["source_class"] == "company_policy" and (in_repo or not allow_policy):
            raise ValueError(f"{source_id}: company_policy chỉ được lưu ở trạm ngoài repo")
        if row["verification_level"] == "article_reviewed":
            if importing:
                raise ValueError(f"{source_id}: import không nhận article_reviewed")
            for field in ("verified_at", "reviewed_by", "article_locator"):
                if not row.get(field):
                    raise ValueError(f"{source_id}: article_reviewed yêu cầu {field}")
        start, end = row.get("effective_from"), row.get("effective_to")
        if start and end and start > end:
            raise ValueError(f"{source_id}: effective_to đứng trước effective_from")
        rows[source_id] = row
    return rows


def _station_files(directory: Path) -> tuple[Path, Path]:
    directory = directory.absolute()
    sources, relations = directory / SOURCES, directory / RELATIONS
    for path in (sources, relations):
        if path.resolve() != directory.resolve() / path.name or path.is_symlink():
            raise ValueError(f"{path.name} phải là tệp trực tiếp trong slot source_registry")
    return sources, relations


def _read_registry(
    directory: Path, schema: dict[str, Any]
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    source_file, relation_file = _station_files(directory)
    sources = _source_rows(source_file, schema["source"])
    relations = list(_records(relation_file, schema["relation"]))
    seen = set()
    for row in relations:
        source_id, target_id = row["source_id"], row["target_id"]
        kind = row["relation_type"]
        if source_id == target_id or source_id not in sources or target_id not in sources:
            raise ValueError(f"{RELATIONS}: quan hệ {source_id} → {target_id} sai định danh")
        key = (source_id, target_id, kind)
        if key in seen:
            raise ValueError(f"{RELATIONS}: quan hệ {key} bị trùng")
        seen.add(key)
        if kind == "supersedes":
            start = sources[source_id].get("effective_from")
            end = sources[source_id].get("effective_to")
            if sources[source_id].get("status") == "draft" or (start and row["effective_from"] < start):
                raise ValueError(f"{RELATIONS}: văn bản thay thế {source_id} chưa có hiệu lực")
            if end and row["effective_from"] > end:
                raise ValueError(f"{RELATIONS}: văn bản thay thế {source_id} đã hết hiệu lực trước ngày thay thế")
    return sources, relations


def _init(directory: Path) -> None:
    for path in _station_files(directory):
        try:
            with path.open("x", encoding="utf-8"):
                pass
        except FileExistsError:
            if not path.is_file():
                raise


def _import_sources(directory: Path, path: Path, schema: dict[str, Any]) -> int:
    incoming = _source_rows(path, schema["source"], importing=True)
    source_file, _ = _station_files(directory)
    with write_lock(source_file):
        sources, _ = _read_registry(directory, schema)
        additions = {}
        for source_id, row in incoming.items():
            if row["source_class"] == "company_policy" and _in_repo(source_file):
                raise ValueError(f"{source_id}: company_policy chỉ được lưu ở trạm ngoài repo")
            if source_id not in sources:
                additions[source_id] = row
            elif sources[source_id] != row:
                raise ValueError(f"{source_id}: bản ghi đã có và khác nội dung nhập")
        if additions:
            existing = source_file.read_text(encoding="utf-8-sig")
            if existing and not existing.endswith("\n"):
                existing += "\n"
            new_lines = "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in additions.values())
            write_atomic(source_file, existing + new_lines)
    return len(additions)


def _lookup(
    source_id: str, as_of: date, sources: dict[str, Any], relations: list[dict[str, Any]]
) -> dict[str, Any]:
    if source_id not in sources:
        raise ValueError(f"Không tìm thấy source_id {source_id}")
    row = sources[source_id]
    day = as_of.isoformat()
    declared_status = row.get("status")
    start, end = row.get("effective_from"), row.get("effective_to")
    replacements = sorted({
        relation["source_id"] for relation in relations
        if relation["relation_type"] == "supersedes"
        and relation["target_id"] == source_id
        and relation["effective_from"] <= day
    })
    if declared_status == "draft":
        status = "draft"
    elif start and day < start:
        status = "not_yet_effective"
    elif replacements:
        status = "superseded"
    elif end and day > end:
        status = "expired"
    elif not start or (declared_status == "expired" and not end):
        status = "unknown"
    elif declared_status == "partially_expired":
        status = "partially_expired"
    else:
        status = "in_force"
    citable = (
        status == "in_force"
        and row["source_class"] in ("binding_law", "company_policy")
        and row["authority"] == "official"
        and row["verification_level"] == "article_reviewed"
    )
    return dict(row, as_of=day, status=status, superseded_by=replacements, is_citable=citable)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--station", type=Path, help="Station root")
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("init", "import", "check", "lookup"):
        command = commands.add_parser(name)
        command.add_argument("--station", type=Path, default=argparse.SUPPRESS)
        if name == "import":
            command.add_argument("file", type=Path)
        elif name == "check":
            command.add_argument("file", type=Path, nargs="?", help="Validate a source JSONL file")
        elif name == "lookup":
            command.add_argument("source_id")
            command.add_argument("--as-of", required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    try:
        schema = _schema()
        if args.command == "check" and args.file is not None:
            rows = _source_rows(args.file, schema["source"], allow_policy=False)
            print(f"Hợp lệ: {len(rows)} nguồn")
            return 0
        station = args.station.absolute() if args.station is not None else None
        if args.command == "init":
            root = resolve_root(station)
            standalone = REPO / "workspaces"
            if root == standalone and not (root / "station.json").exists():
                init_station(root)
            directory = resolve_slot("source_registry", station=station, ensure=True)
            _init(directory)
            print(directory)
            if (directory / SOURCES).stat().st_size == 0:
                print("Sổ rỗng, chưa có căn cứ đã kiểm.")
        else:
            directory = resolve_slot("source_registry", station=station)
            if args.command == "import":
                count = _import_sources(directory, args.file, schema)
                print(f"Đã nhập {count} nguồn")
            else:
                sources, relations = _read_registry(directory, schema)
                if args.command == "check":
                    print(f"Hợp lệ: {len(sources)} nguồn, {len(relations)} quan hệ")
                else:
                    result = _lookup(args.source_id, iso_date(args.as_of, "--as-of"), sources, relations)
                    print(json.dumps(result, ensure_ascii=False))
    except StationError as error:
        print(error, file=sys.stderr)
        return error.code
    except (OSError, ValueError, RuntimeError) as error:
        print(f"registry: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
