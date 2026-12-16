# Contributing to Curfew

Curfew is deliberately small: a window and a terminal command that schedule or cancel the
shutdown of a Windows or Ubuntu computer. Changes are welcome when they keep it that way.

## Setup and checks

| Task       | Command                               |
| ---------- | ------------------------------------- |
| Install    | `python -m pip install -e ".[dev]"`   |
| Test       | `python -m pytest`                    |
| Lint       | `ruff check .`                        |
| Run        | `python -m curfew`                    |

Run test and lint before every commit; both must pass, and CI runs them on Ubuntu and Windows.

## Layout

- `curfew/power.py`: validation of the delay, the path of the system command and the only
  place that starts a process.
- `curfew/cli.py`: argument parsing, the terminal confirmation and exit codes.
- `curfew/gui.py`: the Tk window; it holds no rules of its own.
- `curfew/assets/`: `curfew.svg` is the icon master; the PNG files and `curfew.ico` are
  rendered from it.
- `curfew/assets/curfew.desktop`: the menu entry shipped with the Linux program.
- `.github/workflows/release.yml`: builds `Curfew.exe` and the Linux archive on every pull
  request and, for a tag `vX.Y.Z` equal to the version in `pyproject.toml` and
  `curfew/__init__.py`, attaches them to a draft release.
- `requirements-build.txt`: hash-locked packaging tool for those builds; regenerate it with
  `echo pyinstaller==X.Y.Z | uv pip compile - --generate-hashes --universal
  --python-version 3.14 --no-header -o requirements-build.txt`.
- `tests/`: pytest; the command runner and the system path are replaced, never executed.

## Rules

- Tests must never execute the real shutdown command, because a mistake turns off the machine
  running them: pass a fake `run` or patch `power.schedule` and `power.cancel`.
- Every process start goes through `power.run_command` with an argument list and an absolute
  path, so the security boundary stays in one module.
- `curfew schedule` gets no flag or environment variable that skips the confirmation, and the
  window's dialog keeps Cancel as its default; unattended activation is what the project
  exists to prevent.
- Curfew keeps no timer, thread, background process, configuration file or network
  connection: the operating system holds the schedule, which keeps resource use at zero once
  the window is closed.
- The standard library is the only runtime dependency.

## Generated files

`curfew/assets/*.png`, `curfew/assets/curfew.ico` and `requirements-build.txt` are generated;
change the source and generate them again instead of editing them.

## Discuss first

Open an issue before working on a new runtime dependency, a new power action (restart,
suspend), a new platform or anything that runs with elevated privileges. Publishing a draft
release is the maintainer's decision.

## Commits

English, imperative subject of at most 72 characters without a type prefix; a body only when
there is a reason to explain. One change per commit, with its test.
