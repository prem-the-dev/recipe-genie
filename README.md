# recipe-genie

A **free-stack**, zero-API-key recipe suggester. Tell it what ingredients you
already have and it suggests recipes from a bundled local dataset — no network
calls, no LLM, no API keys, no paid services.

> **Free-stack note:** 100% Python standard library. No `pip install` required.
> No email sign-up, no accounts, no external API. Runs fully offline.

## Persona chain (company hierarchy)
- **ARCHITECT** — design
- **junior-dev** (DEV) — implementation
- **QA_LEAD** — quality review
- **SECURITY_ENGINEER** — security review
- **premthedev** — publish

## Features
- `suggest` — given ingredients you have, ranked recipe suggestions with coverage %.
- `list` — list every bundled recipe.
- Optional web UI (`webui.py`) — a zero-dependency `http.server` front end.

## Usage
```bash
# CLI
python recipe_genie.py suggest --have "eggs, milk, butter" --top 5
python recipe_genie.py suggest --have "bread, cheese" --strict
python recipe_genie.py list

# Web UI
python webui.py --port 8000
# open http://127.0.0.1:8000/
```

## Tests
```bash
python tests.py          # stdlib unittest, no deps
python -m py_compile recipe_genie.py webui.py tests.py
```

## Data
`data/recipes.json` ships ~12 starter recipes. Edit or extend it freely; the
loader degrades gracefully if the file is missing.

## License
MIT — do whatever you like.
