"""Tests for the OverworldForge CLI."""

import json
import re
from pathlib import Path

from PIL import Image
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


def test_export_help():
    result = runner.invoke(app, ["export", "--help"])

    assert result.exit_code == 0

    output = normalize_output(result.output)

    assert "--input" in output
    assert "--output-dir" in output
    assert "--tile-size" in output
    assert "--max-zoom" in output


def test_export_map(tmp_path: Path):
    input_path = tmp_path / "world.png"
    output_dir = tmp_path / "web"

    with Image.new("RGB", (64, 32), "green") as image:
        image.save(input_path)

    result = runner.invoke(
        app,
        [
            "export",
            "--input",
            str(input_path),
            "--output-dir",
            str(output_dir),
            "--tile-size",
            "16",
        ],
    )

    assert result.exit_code == 0
    assert "Exported tiles: 10" in result.output

    assert len(list((output_dir / "tiles").rglob("*.png"))) == 10

    with (output_dir / "metadata.json").open(encoding="utf-8") as file:
        metadata = json.load(file)

    assert metadata["max_zoom"] == 1
    assert metadata["total_tiles"] == 10


def test_export_missing_input(tmp_path: Path):
    result = runner.invoke(
        app,
        [
            "export",
            "--input",
            str(tmp_path / "missing.png"),
        ],
    )

    assert result.exit_code == 1


def test_export_existing_tiles(tmp_path: Path):
    input_path = tmp_path / "world.png"
    output_dir = tmp_path / "web"
    tiles_dir = output_dir / "tiles"

    tiles_dir.mkdir(parents=True)

    existing_file = tiles_dir / "existing.png"
    existing_file.write_bytes(b"existing")

    with Image.new("RGB", (64, 32)) as image:
        image.save(input_path)

    result = runner.invoke(
        app,
        [
            "export",
            "--input",
            str(input_path),
            "--output-dir",
            str(output_dir),
            "--tile-size",
            "16",
        ],
    )

    assert result.exit_code == 1
    assert existing_file.read_bytes() == b"existing"
    assert not (output_dir / "metadata.json").exists()


def test_export_invalid_max_zoom(tmp_path: Path):
    input_path = tmp_path / "world.png"
    output_dir = tmp_path / "web"

    with Image.new("RGB", (64, 32)) as image:
        image.save(input_path)

    result = runner.invoke(
        app,
        [
            "export",
            "--input",
            str(input_path),
            "--output-dir",
            str(output_dir),
            "--tile-size",
            "16",
            "--max-zoom",
            "5",
        ],
    )

    assert result.exit_code == 1
    assert not output_dir.exists()
