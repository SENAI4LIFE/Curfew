"""The security boundary: which values are accepted and which command is built."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

from curfew import power
from curfew.errors import CommandError, UnsupportedPlatformError, UsageError


@pytest.mark.parametrize(("value", "expected"), [(1, 1), (1440, 1440), ("30", 30), (" 5 ", 5)])
def test_validate_minutes_accepts_the_allowed_range(value: int | str, expected: int) -> None:
    assert power.validate_minutes(value) == expected


@pytest.mark.parametrize(
    "value",
    [0, 1441, -1, "0", "1441", "", "-5", "+5", "1.5", "1e2", "10; reboot", "/a", "٣٠", True, 1.0],
)
def test_validate_minutes_rejects_everything_else(value: object) -> None:
    with pytest.raises(UsageError):
        power.validate_minutes(value)


def test_schedule_arguments_convert_minutes_to_seconds_on_windows() -> None:
    assert power.schedule_arguments(2, "win32") == ["/s", "/t", "120"]


def test_schedule_arguments_on_linux() -> None:
    assert power.schedule_arguments(2, "linux") == ["+2"]


def test_schedule_arguments_validate_the_delay() -> None:
    with pytest.raises(UsageError):
        power.schedule_arguments(0, "linux")


def test_cancel_arguments() -> None:
    assert power.cancel_arguments("win32") == ["/a"]
    assert power.cancel_arguments("linux") == ["-c"]


def test_executable_on_windows_comes_from_the_system_directory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "shutdown.exe").write_bytes(b"")
    monkeypatch.setattr(power, "windows_system_directory", lambda: str(tmp_path))
    assert power.shutdown_executable("win32") == str(tmp_path / "shutdown.exe")


def test_executable_ignores_path(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    planted = tmp_path / "shutdown"
    planted.write_text("#!/bin/sh\n")
    planted.chmod(0o755)
    monkeypatch.setenv("PATH", str(tmp_path))
    monkeypatch.setattr(power, "LINUX_EXECUTABLES", (str(tmp_path / "absent"),))
    with pytest.raises(CommandError):
        power.shutdown_executable("linux")


def test_executable_rejects_other_systems() -> None:
    with pytest.raises(UnsupportedPlatformError):
        power.shutdown_executable("darwin")


def test_schedule_and_cancel_run_only_the_system_command(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(power, "shutdown_executable", lambda: "/system/shutdown")
    monkeypatch.setattr(power.sys, "platform", "linux")
    calls: list[list[str]] = []
    power.schedule(15, run=calls.append)
    power.cancel(run=calls.append)
    assert calls == [["/system/shutdown", "+15"], ["/system/shutdown", "-c"]]


def test_schedule_runs_nothing_for_an_invalid_delay(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(power, "shutdown_executable", lambda: "/system/shutdown")
    calls: list[list[str]] = []
    with pytest.raises(UsageError):
        power.schedule(5000, run=calls.append)
    assert calls == []


def test_run_command_reports_a_failing_command(tmp_path: Path) -> None:
    with pytest.raises(CommandError):
        power.run_command([str(tmp_path / "absent")])


def test_run_command_keeps_accents_in_the_system_message() -> None:
    message = "caf\u00e9".encode("oem" if sys.platform == "win32" else "utf-8")
    script = f"import sys; sys.stderr.buffer.write({message!r}); sys.exit(1)"
    with pytest.raises(CommandError, match="^caf\u00e9$"):
        power.run_command([sys.executable, "-c", script])
