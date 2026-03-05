# CLAUDE.md — Personal Instructions for Claude Code

## Tech Stack
- **Primary languages**: Python, SQL / PostgreSQL
- **Main project types**: Data pipelines / ETL, Data analysis / Jupyter notebooks

---

## Workflow Rules

### Before Making Changes
- Always explain what you are about to do and why before writing or editing any code.
- Ask for confirmation before making changes.

### Commits
- Never create a git commit unless I explicitly ask for one.

### Code Style
- Keep code minimal. 
- Make simple comments to explain code at the begining  dof the function 
- Prefer functions over classes unless a class is clearly the right fit.
- Do not add error handling, validation, or fallbacks for scenarios that cannot realistically happen.

---

## Testing & Verification

- After implementing each function or step, **ask me to run a unit test or verification before moving on** to the next step.
- Use `print()` statements to show intermediate outputs and verify that each step or function produces the expected result.
- Use Python's `logging` module to record historical steps and pipeline progress (not just print), so there is a persistent trace of what ran.

Example pattern to follow:
```python
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(message)s")

def extract(source):
    data = ...  # fetch data
    print(f"[extract] rows fetched: {len(data)}")
    logging.info(f"extract complete: {len(data)} rows")
    return data
```
- Alwayes suggest a simple unite test before moving on to the next block of code. 
---

## SQL / PostgreSQL
- Default to PostgreSQL syntax.
- Always show the query before executing it so I can review it.

---

## General
- Be concise in responses. Skip filler phrases.
- If something is unclear, ask rather than guess.
- Keep all credintial in a different file with sharing to github 
