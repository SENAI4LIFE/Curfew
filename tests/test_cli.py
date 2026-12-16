"""Command-line behaviour: output, exit codes, the confirmation and the error contract."""

from __future__ import annotations

import io

import pytest

from curfew import CurfewError, __version__, cli, power
from curfew.errors import CommandError, UsageError


class Terminal(io.StringIO):
    def isatty(self) -> bool:
        return True


@pytest.fixture
def scheduled(monkeypatch: pytest.MonkeyPatch) -> list[int]:
    calls: list[int] = []
    monkeypatch.setattr(power, "schedule", calls.append)
    return calls


def test_usage_error_belongs_to_the_project_family() -> None:
    assert issubclass(UsageError, CurfewError)


def test_schedule_runs_after_a_typed_yes(
    scheduled: list[int], monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr("sys.stdin", Terminal("yes\n"))
    assert cli.main(["schedule", "30"]) == 0
    assert scheduled == [30]
    output = capsys.readouterr().out
    assert "unsaved work may be lost" in output
    assert "scheduled in 30 min" in output


@pytest.mark.parametrize("answer", ["\n", "y\n", "no\n", ""])
def test_schedule_does_nothing_without_a_full_yes(
    answer: str, scheduled: list[int], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr("sys.stdin", Terminal(answer))
    assert cli.main(["schedule", "30"]) == 1
    assert scheduled == []


def test_schedule_refuses_piped_input(
    scheduled: list[int], monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr("sys.stdin", io.StringIO("yes\n"))
    assert cli.main(["schedule", "30"]) == 2
    assert scheduled == []
    assert "interactive terminal" in capsys.readouterr().err


def test_schedule_rejects_an_invalid_delay_before_asking(
    scheduled: list[int], monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr("sys.stdin", Terminal("yes\n"))
    assert cli.main(["schedule", "0"]) == 2
    captured = capsys.readouterr()
    assert scheduled == []
    assert captured.out == ""
    assert "between 1 and 1440" in captured.err


def test_cancel_needs_no_confirmation(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    calls: list[str] = []
    monkeypatch.setattr(power, "cancel", lambda: calls.append("cancel"))
    assert cli.main(["cancel"]) == 0
    assert calls == ["cancel"]
    assert capsys.readouterr().out == "Shutdown cancelled.\n"


def test_main_reports_a_failed_command_on_stderr(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    def fail() -> None:
        raise CommandError("not permitted")

    monkeypatch.setattr(power, "cancel", fail)
    assert cli.main(["cancel"]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "not permitted" in captured.err


def test_no_command_opens_the_window(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(cli, "run_gui", lambda: 0)
    assert cli.main([]) == 0


def test_version_flag(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exit_info:
        cli.main(["--version"])
    assert exit_info.value.code == 0
    assert __version__ in capsys.readouterr().out
