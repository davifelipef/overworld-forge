from pathlib import Path

import numpy as np
from PIL import Image

SOURCE_PATH = Path("output/experiments/hypsometric.png")
OUTPUT_PATH = Path("output/experiments/classified.png")
CACHE_PATH = Path("output/experiments/terrain.npz")

# Reference colors sampled from geographic regions.
REFERENCES = np.array(
    [
        (255, 255, 255),  # Ocean
        (140, 170, 157),  # Grassland
        (122, 171, 148),  # Forest
        (214, 193, 180),  # Dryland
        (199, 188, 174),  # Desert
        (212, 206, 201),  # Mountain
        (237, 239, 252),  # Ice
    ],
    dtype=np.float32,
)

PALETTE = np.array(
    [
        (37, 75, 128),
        (142, 175, 105),
        (56, 102, 65),
        (181, 161, 108),
        (222, 193, 132),
        (140, 120, 101),
        (220, 232, 242),
    ],
    dtype=np.uint8,
)

TERRAIN_NAMES = (
    "Ocean",
    "Grassland",
    "Forest",
    "Dryland",
    "Desert",
    "Mountain",
    "Ice",
)


def classify(rgb: np.ndarray) -> np.ndarray:
    height, width, _ = rgb.shape

    terrain = np.zeros((height, width), dtype=np.uint8)

    for start in range(0, height, 128):
        end = min(start + 128, height)

        block = rgb[start:end].astype(np.float32)

        distances = np.sum(
            (block[:, :, None, :] - REFERENCES) ** 2,
            axis=-1,
        )

        terrain[start:end] = np.argmin(
            distances,
            axis=-1,
        ).astype(np.uint8)

    return terrain


def main() -> None:
    with Image.open(SOURCE_PATH) as image:
        rgb = np.array(image.convert("RGB"))

    terrain = classify(rgb)
    rendered = PALETTE[terrain]

    Image.fromarray(rendered).save(OUTPUT_PATH)

    np.savez_compressed(
        CACHE_PATH,
        terrain=terrain,
    )

    counts = np.bincount(
        terrain.ravel(),
        minlength=len(TERRAIN_NAMES),
    )

    print("Terrain distribution:")

    for name, count in zip(
        TERRAIN_NAMES,
        counts,
        strict=True,
    ):
        percentage = count / terrain.size * 100

        print(f"{name:12}: {count:>10,} pixels ({percentage:.2f}%)")

    print(f"\nPNG size: {OUTPUT_PATH.stat().st_size / 1024**2:.2f} MiB")

    print(f"Cache size: {CACHE_PATH.stat().st_size / 1024**2:.2f} MiB")

    print(f"Map: {OUTPUT_PATH}")
    print(f"Cache: {CACHE_PATH}")


if __name__ == "__main__":
    main()
