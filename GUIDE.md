---
opcos_id: agent-legal-team
area: plugins
kind: guide
index: "40"
links: [GUIDE.vi.md, docs/index.md, workspace.station.json]
cloud: git
title: Agent Legal Team guide
status: active
---

# Agent Legal Team guide

[Tiếng Việt](GUIDE.vi.md)

## Install standalone

Use Python 3.10 or newer. Run the commands from a local Git checkout. If you already have one, open its root folder. Otherwise, get a checkout with:

```powershell
git clone https://github.com/OPC-VN/agent-legal-team.git
cd agent-legal-team
```

From the checkout, use `claude --plugin-dir .` to load the plugin in a Claude Code session. For Codex, the local plugin manifest is `.codex-plugin/plugin.json`. You can also follow the [legal-sources instructions](skills/legal-sources/SKILL.md) directly on any host. The registry itself runs from source with Python and has no extra Python dependencies.

## Install with OpcOS

Use the plugin checkout at `plugins/agent-legal-team` in your OpcOS installation. Load that checkout in your host and run the Python commands from its root. The OpcOS workspace map must register the legal room. Check the resolved location before initializing the registry:

```powershell
python scripts/station_resolve.py root
python scripts/station_resolve.py slot source_registry
```

## Folders created on install

The plugin can be loaded before its workspace is initialized. Both modes store the registry and work products in the resolved workspace.

| Item | Standalone | With OpcOS |
| --- | --- | --- |
| Workspace location | Defaults to `<repo>/workspaces/` in a Git checkout. | `station_resolve.py` maps the plugin's area to the `11_LEGAL` room under the configured workspace root. |
| Who creates folders | Run `python scripts/station_resolve.py init` to create `station.json` and the paths listed below. The first registry `init` also creates this scaffold at the default standalone path. | OpcOS provisions the room from its workspace map. The registry's `init` creates its own slot and files as needed. |
| Environment variables | `WS_AGENT_LEGAL_TEAM` overrides the workspace root. To create the full scaffold at the override, run the workspace initializer explicitly. | `WS_AGENT_LEGAL_TEAM` also overrides the legal room. `OPCOS_ROOT` locates the shared resolver. When unset, the resolver is sought under the parent of `OPCOS_WORKSPACES`. |
| Resolution order | An explicit `--station` takes priority, then `WS_AGENT_LEGAL_TEAM`, then the local `station` setting. With no shared resolver configured, the Git checkout defaults to `workspaces/`. | The same overrides apply before the shared OpcOS resolver. A configured OpcOS resolver must be available for this route. |
| Moving to OpcOS | Keep a copy of the standalone workspace and clear or update overrides that still point to it. | Resolve the destination, initialize it, and transfer records and case files into their corresponding slots. If a destination registry already has records, reconcile them before copying. Run `registry check` on the destination and keep the old workspace until you have verified the move. |

The standalone scaffold is declared in `workspace.station.json` under `standalone_scaffold`. It creates these paths relative to the station:

- `01_LEGAL_STANDARDS/Legal_Source_Registry`
- `01_LEGAL_STANDARDS/Legal_Source_Snapshots`
- `02_LEGAL_DOCUMENTS`
- `03_LEGAL_REVIEWS`
- `99_MEETING_NOTES`

Use a workspace outside the checkout for real cases and company policies. Keep client files in their own client workspace under `_PROJECTS` (a folder inside the workspace, one subfolder per client); keep drafts and sign-off records in the case's designated folders.

## Use the source registry

This walkthrough uses fictional records. Choose a new folder for the demo if the name below already exists. Run the commands in order from the checkout root.

```powershell
$demo = Join-Path $PWD 'workspaces/demo'
python scripts/station_resolve.py init --station $demo
python -m legal_team.registry init --station $demo
python -m legal_team.registry import tests/fixtures/sources.jsonl --station $demo
Copy-Item tests/fixtures/relations.jsonl (Join-Path $demo '01_LEGAL_STANDARDS/Legal_Source_Registry/relations.jsonl')
python -m legal_team.registry check --station $demo
python -m legal_team.registry lookup synthetic-old --as-of 2024-07-15 --station $demo
python -m legal_team.registry lookup synthetic-old --as-of 2024-08-01 --station $demo
```

Bash or another POSIX shell:

```bash
demo="$PWD/workspaces/demo"
python scripts/station_resolve.py init --station "$demo"
python -m legal_team.registry init --station "$demo"
python -m legal_team.registry import tests/fixtures/sources.jsonl --station "$demo"
cp tests/fixtures/relations.jsonl "$demo/01_LEGAL_STANDARDS/Legal_Source_Registry/relations.jsonl"
python -m legal_team.registry check --station "$demo"
python -m legal_team.registry lookup synthetic-old --as-of 2024-07-15 --station "$demo"
python -m legal_team.registry lookup synthetic-old --as-of 2024-08-01 --station "$demo"
```

If `WS_AGENT_LEGAL_TEAM__SLOT_SOURCE_REGISTRY` is set, it takes precedence over `--station` for the source registry slot, so `import` writes to the path set by the variable while `Copy-Item` still copies the relations file into the demo folder, and the lookups can differ from the example. Before running the demo, clear the variable in the current session with `Remove-Item Env:WS_AGENT_LEGAL_TEAM__SLOT_SOURCE_REGISTRY -ErrorAction SilentlyContinue`.

The first registry command creates `sources.jsonl` and `relations.jsonl` in the source registry slot. The import reads one source record per line. `import` accepts source records only; the demo copies the fictional relations file into the registry slot, as the person in charge does for real relations. The two lookups show the same document before and after its replacement date. Omit `--station` when you intend to use the configured workspace. Use `check <file>` to validate a source file before import. Use the [directory of official sources](skills/legal-sources/assets/source-catalog/lookup-places.json) to find documents for a real case. Record their identifying details as `metadata_only` until a reviewer verifies the article.

The lookup uses the event date and the records currently in the registry. Check the document number, exact article or clause, official source, and effect on that date before citing it. A human reviewer records `article_reviewed` after checking the article. [Synthetic date comparison](docs/media/sample-output.md)

## Review and sign

Keep `internal` drafts within your legal team. Place work in `client` mode in that client's workspace. Send drafts for review with status `needs_legal_review`. Only an authorized person can sign and record `approved`, `signed_by`, and `signed_at`. Check the signed record before handing a client the approved version.

Version 0.1.0 has no command-line command for case records; use the Python API from the checkout root:

```python
from legal_team.case import create_case, transition_case

create_case("case-001", mode="client", client_id="client-a")  # writes CASE.json with status draft
transition_case("case-001", "needs_legal_review", client_id="client-a")
```

`CASE.json` is stored at `03_LEGAL_REVIEWS/<case_id>/CASE.json`, or `_PROJECTS/<client_id>/<case_id>/CASE.json` when `client_id` is given. The functions refuse to set `approved` or `signed_by`; the authorized person edits `CASE.json` directly to record `approved`, `signed_by` and `signed_at`.
