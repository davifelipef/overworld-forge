"""Tests for the OverworldForge CLI."""

from typer.testing import CliRunner

from overworld_forge import __version__
from overworld_forge.cli import app

runner = CliRunner()


def test_version() -> None:
    result = runner.invoke(app, ["version"])

    assert result.exit_code == 0
    assert f"OverworldForge {__version__}" in result.output


def test_info() -> None:
    result = runner.invoke(app, ["info"])

    assert result.exit_code == 0
    assert "OverworldForge" in result.output
    assert "Turn real-world geography into retro game maps." in result.output


def test_help() -> None:
    result = runner.invoke(app, ["--help"])

    assert result.exit_code == 0
    assert "version" in result.output
    assert "info" in result.output


def test_download_help() -> None:
    result = runner.invoke(app, ["download", "--help"])

    assert result.exit_code == 0
    assert "--data-dir" in result.output
    assert "--force" in result.output
