# Task Tracker CLI

[![Python](https://img.shields.io/badge/python-3.8%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Dependencies](https://img.shields.io/badge/dependencies-none-brightgreen)](#)
[![Platform](https://img.shields.io/badge/platform-Linux%20%7C%20macOS%20%7C%20Windows-lightgrey)](#)

A lightweight, zero-dependency command-line task tracker written in pure Python. It manages tasks through a simple CRUD interface and persists state to a local JSON file. It's built to behave like a well-mannered Unix tool: predictable output, meaningful exit codes, and nothing to install.

Built as a solution to the [roadmap.sh Task Tracker project](https://roadmap.sh/projects/task-tracker).

```text
$ task-cli add "Rotate TLS certificates on staging"
Task added successfully (ID: 1)

$ task-cli mark-in-progress 1
Task 1 marked as in-progress

$ task-cli list in-progress
[1] Rotate TLS certificates on staging  (in-progress)  created: 2026-12-20T16:28:22  updated: 2026-12-20T16:31:05
```

---

## Table of contents

- [Why this project](#why-this-project)
- [Features](#features)
- [Quick start](#quick-start)
- [Usage](#usage)
- [Exit codes and scripting](#exit-codes-and-scripting)
- [Data model](#data-model)
- [Design decisions](#design-decisions)
- [Project structure](#project-structure)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [Author](#author)

---

## Why this project

CLI tools are the glue of operations work: they run in shells, cron jobs, CI pipelines, and containers. This project focuses on the fundamentals that make a CLI dependable in those settings:

- **No dependencies.** It runs anywhere a Python 3 interpreter exists, so there is no `pip install`, no virtualenv and no supply-chain surface.
- **Scriptable.** It returns exit code `0` on success and `1` on any error, so it composes with `&&`, `||`, `set -e` and CI steps.
- **Defensive input handling.** It validates IDs, statuses, empty descriptions and argument counts, and it fails with a clear message instead of a stack trace.
- **Plain-text state.** Tasks are stored as human-readable JSON that you can inspect, diff and version.

## Features

| Capability | Command |
|---|---|
| Add a task | `add "<description>"` |
| Update a description | `update <id> "<description>"` |
| Delete a task | `delete <id>` |
| Change status | `mark-in-progress <id>`, `mark-done <id>` |
| List all tasks | `list` |
| Filter by status | `list todo`, `list in-progress`, `list done` |

- Auto-incrementing IDs that are **never reused** after a delete (next ID = highest ID + 1)
- ISO-8601 `createdAt` and `updatedAt` timestamps on every task
- The data file is created automatically on first write
- Corrupt JSON is detected and reported safely, and the file is never overwritten

## Quick start

**Requirements:** Python 3.8 or newer. Nothing else.

```bash
git clone https://github.com/mrNiiAmatey/task-tracker-cli.git
cd task-tracker-cli
python3 task-cli.py add "My first task"
```

### Optional: install as a global `task-cli` command

```bash
chmod +x task-cli.py
sudo ln -s "$(pwd)/task-cli.py" /usr/local/bin/task-cli
task-cli list
```

> On Windows, run it with `python task-cli.py <command>`, or create a `task-cli.bat` wrapper on your `PATH`.

## Usage

```text
task-cli add "description"
task-cli update <id> "new description"
task-cli delete <id>
task-cli mark-in-progress <id>
task-cli mark-done <id>
task-cli list [todo | in-progress | done]
```

### Examples

```bash
# Create tasks
task-cli add "Patch nginx to latest stable"
task-cli add "Write Terraform module for S3 buckets"

# Update and progress them
task-cli update 2 "Write Terraform module for versioned S3 buckets"
task-cli mark-in-progress 1
task-cli mark-done 1

# Review
task-cli list
task-cli list done

# Clean up
task-cli delete 2
```

### Error handling

```text
$ task-cli delete 42
Error: No task found with ID 42.

$ task-cli update abc "x"
Error: 'abc' is not a valid task ID. Use a number, like 1.

$ task-cli list archived
Error: Unknown status 'archived'. Use: todo, in-progress, done
```

## Exit codes and scripting

| Code | Meaning |
|---|---|
| `0` | Command succeeded (including `list` with no matching tasks) |
| `1` | Invalid input, missing arguments, unknown command, task not found, or unreadable data file |

Because failures return a non-zero exit code, the tool works inside shell automation:

```bash
# Log a task only if a deploy step fails
./deploy.sh || task-cli add "Investigate failed deploy on $(date +%F)"

# Abort a script if a task ID doesn't exist
set -e
task-cli mark-done 7
```

## Data model

Tasks are written to `tasks.json` in the **current working directory**, so each project folder can have its own task list.

```json
[
  {
    "id": 1,
    "description": "Patch nginx to latest stable",
    "status": "done",
    "createdAt": "2026-12-20T09:14:02",
    "updatedAt": "2026-12-20T11:47:30"
  }
]
```

| Field | Type | Notes |
|---|---|---|
| `id` | integer | Unique and monotonically increasing |
| `description` | string | Must not be empty |
| `status` | string | One of `todo`, `in-progress`, `done` |
| `createdAt` | string | ISO-8601, set once |
| `updatedAt` | string | ISO-8601, refreshed on every change |

## Design decisions

- **Standard library only** (`json`, `os`, `sys`, `datetime`). This keeps the tool portable and auditable, and it starts instantly.
- **Hand-rolled argument parsing** instead of `argparse`. This was a deliberate learning choice to show how `sys.argv` dispatch works under the hood.
- **Read-modify-write persistence.** Every command loads the full file, applies one change and writes it back. That is simple and correct for single-user CLI workloads.
- **Fail fast.** Every invalid state ends the process with a clear message and a non-zero code. The tool never guesses.

## Project structure

```text
task-tracker-cli/
├── task-cli.py   # CLI entry point: commands, validation, persistence
├── tasks.json    # Local data store (generated at runtime)
└── README.md
```

## Roadmap

Planned improvements, aimed at production-grade tooling:

- [ ] Unit tests with `pytest` and a coverage report
- [ ] GitHub Actions CI pipeline (lint with `ruff`, then test, across a Python version matrix)
- [ ] `Dockerfile` for running the CLI in a minimal container
- [ ] Packaging with `pyproject.toml` so the tool installs with `pipx install`
- [ ] Atomic writes (write to a temp file, then rename) to prevent data loss on interruption
- [ ] Configurable data path with a `TASKS_FILE` environment variable
- [ ] `--json` output flag for piping into `jq`

## Contributing

Contributions, issues and feature requests are welcome.

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-change`
3. Commit your changes: `git commit -m "Add my change"`
4. Push the branch and open a pull request

## Author

**[@mrNiiAmatey](https://github.com/mrNiiAmatey)**

If you found this project useful, consider giving it a ⭐.

