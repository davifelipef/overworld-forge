"""Tests for the OverworldForge CLI."""

import re

from typer.testing import CliRunner

from overworld_forge import __version__
from overworld_forge.cli import app

runner = CliRunner()

ANSI_ESCAPE = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")


def normalize_output(output: str) -> str:
    """Remove ANSI escape sequences from CLI output."""
    return ANSI_ESCAPE.sub("", output)


def test_version() -> None:
    result = runner.invoke(app, ["version"])

    assert result.exit_code == 0
    assert f"OverworldForge {__version__}" in normalize_output(result.output)


def test_info() -> None:
    result = runner.invoke(app, ["info"])
    output = normalize_output(result.output)

    assert result.exit_code == 0
    assert "OverworldForge" in output
    assert "Turn real-world geography into retro game maps." in output


def test_help() -> None:
    result = runner.invoke(app, ["--help"])
    output = normalize_output(result.output)

    assert result.exit_code == 0
    assert "version" in output
    assert "info" in output


def test_download_help() -> None:
    result = runner.invoke(app, ["download", "--help"])
    output = normalize_output(result.output)

    assert result.exit_code == 0
    assert "--data-dir" in output
    assert "--force" in output


def test_normalize_output() -> None:
    output = "\x1b[1;36m-\x1b[0m\x1b[1;36m-data\x1b[0m\x1b[1;36m-dir\x1b[0m"

    assert normalize_output(output) == "--data-dir"
