import gzip
import shutil
from pathlib import Path

SOURCE_DIR = Path("output/experiments/gmba")


def main() -> None:
    print("GMBA Dataset Compression")
    print("=" * 60)

    for source in sorted(SOURCE_DIR.glob("mountains_*.geojson")):
        destination = source.with_suffix(".geojson.gz")

        with (
            source.open("rb") as input_file,
            gzip.open(
                destination,
                "wb",
                compresslevel=9,
            ) as output_file,
        ):
            shutil.copyfileobj(input_file, output_file)

        original_size = source.stat().st_size
        compressed_size = destination.stat().st_size

        reduction = (1 - compressed_size / original_size) * 100

        print(f"\nDataset: {source.stem}")
        print(f"Original: {original_size / 1024**2:.2f} MiB")
        print(f"Compressed: {compressed_size / 1024**2:.2f} MiB")
        print(f"Reduction: {reduction:.2f}%")
        print(f"Output: {destination}")


if __name__ == "__main__":
    main()
