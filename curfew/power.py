"""Scheduling and cancelling the operating system's shutdown.

The operating system keeps the timer: Curfew starts the system's own ``shutdown`` command once
and exits, so nothing of Curfew has to stay running and a scheduled shutdown survives closing
the window.

Security boundary, enforced here and nowhere else:

- The only two actions are "shut down after N minutes" and "cancel". No caller can pass a
  command, a flag or free text; the single variable part of the argument list is an integer
  between ``MIN_MINUTES`` and ``MAX_MINUTES``.
- The command runs without a shell and as a list of arguments, so no value is ever parsed as
  shell syntax.
- The executable is addressed by absolute path in a directory only administrators can write
  to, never looked up through ``PATH``, so a program planted earlier in ``PATH`` or in the
  current directory cannot take its place. On Windows the system directory comes from the
  kernel rather than from the ``SystemRoot`` environment variable, which a caller can change.
- Curfew never asks for or uses elevated privileges; the operating system decides whether the
  current user may shut the machine down.
"""

from __future__ import annotations

import re
import subprocess
import sys
from collections.abc import Callable, Sequence
from pathlib import Path

from .errors import CommandError, UnsupportedPlatformError, UsageError

MIN_MINUTES = 1
MAX_MINUTES = 1440
COMMAND_TIMEOUT_SECONDS = 15
LINUX_EXECUTABLES = ("/usr/sbin/shutdown", "/sbin/shutdown")

Runner = Callable[[Sequence[str]], None]


def validate_minutes(value: int | str) -> int:
    """Return ``value`` as a whole number of minutes within the allowed range.

    Text is accepted only as one to four ASCII digits, so signs, decimals, exponents and
    non-ASCII digits are rejected before any conversion. Raises ``UsageError`` otherwise.
    """
    if isinstance(value, str):
        text = value.strip()
        if not re.fullmatch(r"[0-9]{1,4}", text):
            raise UsageError("minutes must be a whole number")
        value = int(text)
    elif isinstance(value, bool) or not isinstance(value, int):
        raise UsageError("minutes must be a whole number")
    if not MIN_MINUTES <= value <= MAX_MINUTES:
        raise UsageError(f"minutes must be between {MIN_MINUTES} and {MAX_MINUTES}")
    return value


def confirmation_question(minutes: int) -> str:
    """Return the question that the window and the terminal ask before scheduling.

    It names the risk to unsaved work because ``shutdown.exe`` forces programs to close
    whenever its delay is greater than zero, and has no option to turn that off.
    """
    return (
        f"Shut down this computer in {minutes} min? "
        "Open programs will be closed and unsaved work may be lost."
    )


def windows_system_directory() -> str:
    """Return the Windows system directory as reported by the kernel."""
    import ctypes

    buffer = ctypes.create_unicode_buffer(260)
    length = ctypes.windll.kernel32.GetSystemDirectoryW(buffer, len(buffer))
    if not 0 < length < len(buffer):
        raise CommandError("could not locate the Windows system directory")
    return buffer.value


def shutdown_executable(platform: str | None = None) -> str:
    """Return the absolute path of the system's shutdown command.

    Raises ``UnsupportedPlatformError`` on any system other than Windows and Linux, and
    ``CommandError`` when the command is not where the system keeps it.
    """
    platform = sys.platform if platform is None else platform
    if platform == "win32":
        candidates = (str(Path(windows_system_directory()) / "shutdown.exe"),)
    elif platform.startswith("linux"):
        candidates = LINUX_EXECUTABLES
    else:
        raise UnsupportedPlatformError(f"unsupported operating system: {platform}")
    for candidate in candidates:
        if Path(candidate).is_file():
            return candidate
    raise CommandError("the system's shutdown command was not found")


def schedule_arguments(minutes: int, platform: str | None = None) -> list[str]:
    """Return the arguments that schedule a shutdown ``minutes`` from now."""
    platform = sys.platform if platform is None else platform
    minutes = validate_minutes(minutes)
    if platform == "win32":
        return ["/s", "/t", str(minutes * 60)]
    return [f"+{minutes}"]


def cancel_arguments(platform: str | None = None) -> list[str]:
    """Return the arguments that cancel a scheduled shutdown."""
    platform = sys.platform if platform is None else platform
    return ["/a"] if platform == "win32" else ["-c"]


def run_command(command: Sequence[str]) -> None:
    """Run ``command`` without a shell; raise ``CommandError`` unless it exits with 0.

    On Windows the output is decoded as the OEM code page, which is what ``shutdown.exe``
    writes; Python would assume the ANSI code page or UTF-8, depending on its version.
    """
    try:
        result = subprocess.run(
            list(command),
            stdin=subprocess.DEVNULL,
            capture_output=True,
            encoding="oem" if sys.platform == "win32" else None,
            errors="replace",
            timeout=COMMAND_TIMEOUT_SECONDS,
            check=False,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        raise CommandError(f"could not run the shutdown command: {error}") from error
    if result.returncode != 0:
        detail = (result.stderr or result.stdout).strip()
        raise CommandError(detail or f"the shutdown command exited with {result.returncode}")


def schedule(minutes: int, run: Runner = run_command) -> None:
    """Ask the operating system to shut down ``minutes`` from now."""
    arguments = schedule_arguments(minutes)
    run([shutdown_executable(), *arguments])


def cancel(run: Runner = run_command) -> None:
    """Ask the operating system to cancel the scheduled shutdown."""
    run([shutdown_executable(), *cancel_arguments()])
