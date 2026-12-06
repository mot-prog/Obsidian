---
tags:
  - python
  - venv
  - uv
  - cli
  - troubleshooting
aliases:
  - Fix broken venv
  - Recreate uv environment
---
When a Python virtual environment breaks (e.g., after moving a project directory or upgrading system Python), you can quickly recreate it using `uv`. 

## Steps to Recreate

```bash
# 1. Deactivate the broken environment (ignore any errors if it says command not found)
deactivate

# 2. Delete the broken virtual environment
rm -rf .venv

# 3. Create a brand new virtual environment in your current, new path
uv venv

# 4. Activate the new environment
source .venv/bin/activate

# 5. Reinstall packages (e.g., lerobot) - this will be instant thanks to uv's cache
uv pip install lerobot

## Quand `pip install` est bloqué sur cette machine (PEP 668 + `~/.local` read-only)

Root cause distinct d'un venv cassé : ici `pip install` échoue de deux façons — environnement *externally-managed* (PEP 668) **et** `~/.local` en lecture seule (donc `pip install --user` échoue aussi). Working pattern :

```bash
python3 -m venv .venv        # dans le repo
echo .venv/ >> .gitignore
.venv/bin/python3 script.py  # scipy 1.18.1 installé ainsi
```

> Source: DSH conversation "Windowing Exercise Markdown Update" (2026-11-20)