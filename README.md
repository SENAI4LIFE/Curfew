<p align="center">
  <img src="curfew/assets/curfew-256.png" width="96" alt="Curfew icon: a white power symbol on an indigo tile">
</p>

# Curfew

Curfew schedules or cancels the shutdown of a Windows or Ubuntu computer after a chosen delay.

[![CI](https://github.com/SENAI4LIFE/Curfew/actions/workflows/ci.yml/badge.svg)](https://github.com/SENAI4LIFE/Curfew/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.11%2B-3776ab.svg)](https://www.python.org/downloads/)
[![Lint: Ruff](https://img.shields.io/badge/lint-ruff-000000.svg)](https://github.com/astral-sh/ruff)
[![Platforms](https://img.shields.io/badge/platform-Windows%20%7C%20Ubuntu-lightgrey.svg)](#requirements)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

Turning a computer off after a download, a render or a film means remembering the right
`shutdown` flags and converting minutes to seconds. Curfew is a small window, and an
equivalent terminal command, that takes a number of minutes, asks for confirmation and hands
the timer to the operating system. It then has nothing left to do: the window can be closed
and no process of Curfew stays running. It does not restart, suspend, hibernate or lock the
computer, does not run at a clock time or on a recurring schedule, and does not start with the
system.

## Requirements

- Windows 10 or newer, or Ubuntu 22.04 or newer
- Python 3.11 or newer with Tk, which the python.org installer for Windows includes; on Ubuntu
  install `python3-tk`. The released programs for Windows and Ubuntu carry their own and need
  neither.

## Installation

### Windows

Download `Curfew.exe` from the [releases page](https://github.com/SENAI4LIFE/Curfew/releases)
and run it; it opens the window and needs no Python. The file is not code-signed, so Windows
SmartScreen may ask for confirmation on the first run. `Curfew.exe.sha256` holds its SHA-256
checksum, which `Get-FileHash Curfew.exe` must reproduce.

For the terminal command as well, install from a checkout with pipx (recommended) or pip:

```
pipx install .
python -m pip install .
```

### Ubuntu

Download `curfew-linux-x86_64.tar.gz` from the
[releases page](https://github.com/SENAI4LIFE/Curfew/releases). It holds the program, which
needs no Python, with its menu entry and icon. Install them for the current user:

```
tar -xzf curfew-linux-x86_64.tar.gz
install -D curfew ~/.local/bin/curfew
install -Dm644 curfew.desktop ~/.local/share/applications/curfew.desktop
install -Dm644 curfew.png ~/.local/share/icons/hicolor/256x256/apps/curfew.png
```

Curfew then appears in the applications menu. If `~/.local/bin` did not exist before, log out
and in once so the session finds it. `curfew-linux-x86_64.tar.gz.sha256` holds the archive's
SHA-256 checksum for `sha256sum -c`.

For the terminal command as well, install from a checkout. Ubuntu does not allow `pip install`
into the system Python, so use a virtual environment created with access to the system's Tk
binding:

```
sudo apt install python3-tk python3-venv
python3 -m venv --system-site-packages .venv
source .venv/bin/activate
python -m pip install .
```

## Usage

Open the window with `curfew` (or `curfew-gui` on Windows, which opens no console window),
choose the minutes and press Schedule. Cancel shutdown removes a pending shutdown.

The same from a terminal:

```
curfew schedule 45
curfew cancel
```

The delay is a whole number of minutes from 1 to 1440 (24 hours). On Windows a shutdown that
is already pending must be cancelled before another one can be scheduled; on Ubuntu the new
delay replaces the pending one.

Save your work before the delay ends: the system closes open programs when it shuts down, and
Windows forces them to close without asking to save.

### Safeguards and their limits

- Scheduling always asks for confirmation. The window's dialog defaults to Cancel, and
  `curfew schedule` requires `yes` typed at an interactive terminal: there is no flag to skip
  it and piped or redirected input is refused, so a script or a scheduled task cannot make
  Curfew shut the computer down.
- Curfew can run exactly two things: the system's shutdown command with a validated number,
  or with its cancel flag. The command is addressed by its absolute system path, never through
  `PATH`, and runs without a shell.
- Curfew opens no network port, reads no configuration file, stores nothing and never asks for
  elevated privileges.

These safeguards cover what can be done through Curfew. They do not restrict the operating
system: a program already running under the same user account can call the system's shutdown
command itself. Whether a user may shut the machine down at all is decided by the operating
system; on Ubuntu a user who is not on the local active session, for example over SSH, is
refused.

## Development

```
python -m pip install -e ".[dev]"
python -m pytest
ruff check .
```

The tests never run the real shutdown command. [CONTRIBUTING.md](CONTRIBUTING.md) describes
the layout and the rules a change has to keep.

## License

MIT. See [LICENSE](LICENSE).
