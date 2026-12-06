# dle-solver

Automation scripts to solve multiple "-dle" guessing games using Selenium.

## Requirements

- macOS (tested)
- Python 3.10+
- Firefox installed
- geckodriver available at `/opt/homebrew/bin/geckodriver`

Install geckodriver (Homebrew example):

```bash
brew install geckodriver
```

## First-time setup

From the project root:

```bash
make setup
```

This will:

- create `venv` if missing
- install dependencies from `requirements.txt`

`make run` and `make load` also run setup automatically when needed.

## Main workflows

### 1) Run solver

```bash
make run
```

You will see a list of URL IDs and must input at least one, for example:

```text
1 2 4
```

To skip the prompt, pass the IDs directly:

```bash
make run IDS="1 2 4"
```

Behavior:

- valid IDs are used
- invalid IDs are ignored
- at least one valid ID is required
- before solving, it shows the last updated date from the first line of each database file
- if a database file has no valid date on its first line, it asks whether to run the load now or run as is
- if the database is more than 2 weeks old, it warns that new champions may have been released and offers the load prompt

### 2) Refresh/load databases

```bash
make load
```

You will see the same URL ID list and must choose which databases to refresh. To skip the prompt:

```bash
make load IDS="1 2 4"
```

Behavior:

- valid IDs are loaded
- invalid IDs are ignored
- at least one valid ID is required
- if a database was updated less than 1 day ago, it asks whether to load it anyway

## Optional direct commands

Run solver directly:

```bash
python3 main.py 1 2
```

Refresh databases directly:

```bash
python3 refresh.py 1 2
```

Run interactively (prompts for IDs):

```bash
python3 main.py
python3 refresh.py
```

## Troubleshooting

- If Selenium fails to start Firefox, verify geckodriver path in `utils.py`.
- If a database file is missing, run `make load` first.
- If dependencies are missing, rerun `make setup`.
