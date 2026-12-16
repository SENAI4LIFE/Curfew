"""Command-line interface.

Parsing and exit codes live here and nowhere else: 0 on success, 2 on a usage error, 1 on any
other ``CurfewError`` or when the confirmation is declined. Messages go to stderr; results go
to stdout.

``schedule`` has no flag that skips the confirmation and refuses to run unless standard input
is a terminal. The answer therefore has to be typed by a person at the keyboard: a script, a
scheduled task or a pipe cannot make Curfew shut the computer down. ``cancel`` only removes a
pending shutdown, so it needs no confirmation.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from typing import TextIO

from . import __version__, power
from .errors import CurfewError, UsageError


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="curfew",
        description="Schedule or cancel the shutdown of this computer. "
        "Without a command, open the window.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = parser.add_subparsers(dest="command")
    schedule = commands.add_parser("schedule", help="shut down after a number of minutes")
    schedule.add_argument(
        "minutes", help=f"whole minutes, {power.MIN_MINUTES} to {power.MAX_MINUTES}"
    )
    commands.add_parser("cancel", help="cancel the scheduled shutdown")
    return parser


def confirm(minutes: int, stdin: TextIO) -> bool:
    """Ask at the terminal whether to shut down in ``minutes``; only ``yes`` confirms.

    Raises ``UsageError`` when ``stdin`` is not a terminal.
    """
    if not stdin.isatty():
        raise UsageError("schedule asks for confirmation and needs an interactive terminal")
    print(f"Shut down this computer in {minutes} min? Type yes to confirm: ", end="", flush=True)
    return stdin.readline().strip().lower() == "yes"


def run_gui() -> int:
    try:
        from . import gui
    except ImportError as error:
        raise CurfewError(f"the window needs Tk, which this Python lacks: {error}") from error
    return gui.main()


def run(args: argparse.Namespace) -> int:
    if args.command is None:
        return run_gui()
    if args.command == "cancel":
        power.cancel()
        print("Shutdown cancelled.")
        return 0
    minutes = power.validate_minutes(args.minutes)
    if not confirm(minutes, sys.stdin):
        print("Not scheduled.")
        return 1
    power.schedule(minutes)
    print(f"Shutdown scheduled in {minutes} min. Run 'curfew cancel' to cancel it.")
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return run(args)
    except UsageError as error:
        print(f"curfew: {error}", file=sys.stderr)
        return 2
    except CurfewError as error:
        print(f"curfew: {error}", file=sys.stderr)
        return 1
