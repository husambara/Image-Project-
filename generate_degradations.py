"""Generate reproducible controlled degradations from development references."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter


ROOT = Path(__file__).resolve().parent
SOURCE_MANIFEST = ROOT / "data" / "source_manifest.csv"
OUTPUT_ROOT = ROOT / "data" / "degraded" / "development"
OUTPUT_MANIFEST = ROOT / "data" / "degradation_manifest.csv"

BASE_SEED = 20261210
GAUSSIAN_SIGMA = 20.0
SALT_AND_PEPPER_FRACTION = 0.05
ILLUMINATION_MIN_FACTOR = 0.60
ILLUMINATION_MAX_FACTOR = 1.00
BLUR_RADIUS = 2.0


def stable_seed(source_group: str, degradation: str) -> int:
    key = f"{BASE_SEED}|{source_group}|{degradation}".encode("utf-8")
    return int.from_bytes(hashlib.sha256(key).digest()[:4], "big")


def gaussian_noise(image: np.ndarray, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    noise = rng.normal(0.0, GAUSSIAN_SIGMA, image.shape)
    return np.clip(np.rint(image.astype(np.float32) + noise), 0, 255).astype(np.uint8)


def salt_and_pepper(image: np.ndarray, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    output = image.copy()
    selected = rng.random(image.shape) < SALT_AND_PEPPER_FRACTION
    salt = rng.random(image.shape) < 0.5
    output[selected & salt] = 255
    output[selected & ~salt] = 0
    return output


def uneven_illumination(image: np.ndarray) -> np.ndarray:
    factors = np.linspace(
        ILLUMINATION_MIN_FACTOR,
        ILLUMINATION_MAX_FACTOR,
        image.shape[1],
        dtype=np.float32,
    )
    output = image.astype(np.float32) * factors[np.newaxis, :]
    return np.clip(np.rint(output), 0, 255).astype(np.uint8)


def make_variants(image: Image.Image, source_group: str) -> list[tuple[str, int, dict, Image.Image]]:
    gray = image.convert("L")
    array = np.asarray(gray, dtype=np.uint8)
    variants = []

    seed = stable_seed(source_group, "gaussian_noise")
    variants.append((
        "gaussian_noise",
        seed,
        {"sigma": GAUSSIAN_SIGMA},
        Image.fromarray(gaussian_noise(array, seed), mode="L"),
    ))

    seed = stable_seed(source_group, "salt_and_pepper")
    variants.append((
        "salt_and_pepper",
        seed,
        {"fraction": SALT_AND_PEPPER_FRACTION, "salt_fraction": 0.5},
        Image.fromarray(salt_and_pepper(array, seed), mode="L"),
    ))

    variants.append((
        "uneven_illumination",
        stable_seed(source_group, "uneven_illumination"),
        {
            "direction": "left_to_right",
            "min_factor": ILLUMINATION_MIN_FACTOR,
            "max_factor": ILLUMINATION_MAX_FACTOR,
        },
        Image.fromarray(uneven_illumination(array), mode="L"),
    ))

    variants.append((
        "blur",
        stable_seed(source_group, "blur"),
        {"gaussian_radius_pixels": BLUR_RADIUS},
        gray.filter(ImageFilter.GaussianBlur(radius=BLUR_RADIUS)),
    ))
    return variants


def development_references() -> list[dict[str, str]]:
    with SOURCE_MANIFEST.open("r", newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))

    groups: dict[str, dict[str, str]] = {}
    for row in rows:
        if row["split"] != "development" or row["clean_reference"].lower() != "true":
            continue
        groups.setdefault(row["source_group"], row)
    return list(groups.values())


def main() -> None:
    references = development_references()
    if not references:
        raise SystemExit("No clean development references were found in data/source_manifest.csv")

    OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
    manifest_rows = []
    for row in references:
        source_path = ROOT / row["file"]
        if not source_path.is_file():
            raise FileNotFoundError(f"Source image is missing: {source_path}")

        with Image.open(source_path) as opened:
            source = opened.convert("L")
            variants = make_variants(source, row["source_group"])
            source_output = OUTPUT_ROOT / row["source_group"]
            source_output.mkdir(parents=True, exist_ok=True)

            for degradation, seed, parameters, result in variants:
                output_path = source_output / f"{degradation}.png"
                result.save(output_path)
                manifest_rows.append({
                    "source_group": row["source_group"],
                    "source_file": row["file"],
                    "split": "development",
                    "degradation": degradation,
                    "seed": str(seed),
                    "parameters": json.dumps(parameters, sort_keys=True),
                    "output_file": output_path.relative_to(ROOT).as_posix(),
                })

    with OUTPUT_MANIFEST.open("w", newline="", encoding="utf-8") as stream:
        fields = [
            "source_group", "source_file", "split", "degradation",
            "seed", "parameters", "output_file",
        ]
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(manifest_rows)

    print(f"Generated {len(manifest_rows)} variants from {len(references)} clean development references.")
    print(f"Output directory: {OUTPUT_ROOT.relative_to(ROOT).as_posix()}")
    print(f"Settings manifest: {OUTPUT_MANIFEST.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
