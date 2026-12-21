---
opcos_id: agent-legal-team
area: plugins
kind: entry
index: "40"
links: [README.vi.md, GUIDE.md]
cloud: git
title: Agent Legal Team
---

# Agent Legal Team

![A source record, an effective-date timeline, and a review sheet](docs/media/hero.svg)

**Version 0.1.0 · Initial release candidate.** [Tiếng Việt](README.vi.md)

## Features

Keep a local register of Vietnamese legal sources and check what the register says about a document on the date of an event. The first version tracks source details, replacement dates, and whether a human reviewer has verified the cited article. This is not legal advice.

## Install

Use Python 3.10 or newer and open a local copy of this repository. Follow the guide to load the plugin and find the folder where it will keep your records. Run the registry commands from the repository root. [Installation guide](GUIDE.md)

## Usage

Use `internal` for drafts that stay with your legal team. Use `client` for drafts intended for a client. Drafts submitted for review stay in `needs_legal_review` until someone decides their outcome. Only an authorized person may sign and record `approved`. Release a client deliverable only after that approval.

Version 0.1.0 has no command-line command for case records; use the Python API:

```python
from legal_team.case import create_case, transition_case

create_case("case-001", mode="internal")  # writes CASE.json with status draft
transition_case("case-001", "needs_legal_review")  # ask for review
```

`CASE.json` is stored in the case folder under the review slot (`03_LEGAL_REVIEWS/<case_id>/`), or under `_PROJECTS/<client_id>/<case_id>/` for a client case. The functions refuse to set `approved` or `signed_by`: the authorized person edits `CASE.json` directly to record `approved`, `signed_by` and `signed_at`.

## Skills and commands

Ask your assistant to use the `legal-sources` skill when you need to find official sources or check a document for a given date. The registry commands initialize the register, import source details, check the records, and look up one document. [Skill instructions](skills/legal-sources/SKILL.md)

## Demo

Two fictional records show how the same document changes from in force to superseded when its replacement takes effect. The example also shows why an entry with basic identifying details still needs an article review before citation. [Sample output](docs/media/sample-output.md)

## Engines and models

The registry uses the Python standard library and runs locally. The plugin supplies no separate engine or model. When you use the skill through an assistant, the assistant uses the model selected in its host.

## OpcOS

Agent Legal Team is part of the OpcOS ecosystem and also works standalone. A standalone checkout can create its own local work folder. With OpcOS, the shared workspace map directs the plugin to the legal department's room.

## Author

Nguyễn Quang Đức and the OPC Vietnam community are credited for this project. Visit the author’s website or the GitHub organization for project information and ways to follow its development. [Author website](https://opc-os.one) · [GitHub organization](https://github.com/OPC-VN)

## License

The MIT license allows you to use, copy, modify, and redistribute this software, including for commercial use. Keep the copyright and permission notices with copies or substantial portions of the software. [Full license](LICENSE)
