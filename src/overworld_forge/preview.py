"""Serve generated maps through the bundled web viewer."""

import webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from importlib.resources import as_file, files
from pathlib import Path
from urllib.parse import unquote, urlsplit


class PreviewRequestHandler(SimpleHTTPRequestHandler):
    """Serve viewer assets and generated map files."""

    def __init__(
        self,
        *args,
        viewer_dir: Path,
        data_dir: Path,
        **kwargs,
    ):
        self.viewer_dir = viewer_dir.resolve()
        self.data_dir = data_dir.resolve()

        super().__init__(
            *args,
            directory=str(self.viewer_dir),
            **kwargs,
        )

    def translate_path(self, path: str) -> str:
        """Resolve requests within the permitted directories."""
        request_path = unquote(urlsplit(path).path)

        if request_path.startswith("/data/"):
            root = self.data_dir
            relative_path = request_path.removeprefix("/data/")
        else:
            root = self.viewer_dir
            relative_path = request_path.lstrip("/") or "index.html"

        target = (root / relative_path).resolve()

        if not target.is_relative_to(root):
            return str(root / "__not_found__")

        return str(target)

    def list_directory(self, path):
        """Prevent directory listings."""
        self.send_error(403, "Directory listing is disabled.")
        return None

    def end_headers(self) -> None:
        """Allow caching while requiring resource revalidation."""
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()


def serve_preview(
    data_dir: Path,
    port: int = 8000,
    open_browser: bool = True,
) -> None:
    """Start the local map preview server."""
    data_dir = data_dir.resolve()

    metadata_path = data_dir / "metadata.json"
    tiles_dir = data_dir / "tiles"

    if not metadata_path.is_file():
        raise FileNotFoundError(f"Map metadata not found: {metadata_path}")

    if not tiles_dir.is_dir():
        raise FileNotFoundError(f"Map tiles not found: {tiles_dir}")

    viewer_resource = files("overworld_forge").joinpath("assets").joinpath("viewer")

    with as_file(viewer_resource) as viewer_dir:

        def handler(*args, **kwargs):
            return PreviewRequestHandler(
                *args,
                viewer_dir=viewer_dir,
                data_dir=data_dir,
                **kwargs,
            )

        with ThreadingHTTPServer(
            ("127.0.0.1", port),
            handler,
        ) as server:
            actual_port = server.server_address[1]
            url = f"http://127.0.0.1:{actual_port}/"

            print(f"OverworldForge Preview: {url}")
            print("Press Ctrl+C to stop the server.")

            if open_browser:
                webbrowser.open(url)

            try:
                server.serve_forever()
            except KeyboardInterrupt:
                print("\nPreview server stopped.")
