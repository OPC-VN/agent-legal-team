---
opcos_id: agent-legal-team
area: plugins
kind: reference
index: "40"
links: [sample-output.vi.md, ../../tests/fixtures/sources.jsonl, ../../tests/fixtures/relations.jsonl]
cloud: git
title: Fictional source lookup output
status: active
---

# Source lookup by event date

[Tiếng Việt](sample-output.vi.md)

This demonstration uses the [fictional source records](../../tests/fixtures/sources.jsonl) and [fictional replacement relation](../../tests/fixtures/relations.jsonl). The relation says that `synthetic-new` replaces `synthetic-old` starting August 1, 2024. The table shows selected fields from the registry lookup after both files are loaded.

| Event date | Source ID | Status | Replacement | Can cite |
| --- | --- | --- | --- | --- |
| 2024-07-15 | `synthetic-old` | `in_force` | None recorded for that date | No |
| 2024-08-01 | `synthetic-old` | `superseded` | `synthetic-new` | No |

The records are marked `metadata_only`. Even when the date check returns `in_force`, the result reports `is_citable: false` because the article has yet to be verified.
