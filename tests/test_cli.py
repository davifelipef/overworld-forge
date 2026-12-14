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


def test_generate_help() -> None:
    result = runner.invoke(app, ["generate", "--help"])
    output = normalize_output(result.output)

    assert result.exit_code == 0
    assert "--width" in output
    assert "--height" in output
    assert "--data-dir" in output
    assert "--output" in output


def test_generate_invalid_dimensions() -> None:
    result = runner.invoke(
        app,
        [
            "generate",
            "--width",
            "100",
            "--height",
            "100",
        ],
    )

    assert result.exit_code == 1
    assert "2:1 aspect ratio" in normalize_output(result.output)


def test_generate_invalid_extension() -> None:
    result = runner.invoke(
        app,
        [
            "generate",
            "--output",
            "world.jpg",
        ],
    )

    assert result.exit_code == 1
    assert ".png extension" in normalize_output(result.output)
