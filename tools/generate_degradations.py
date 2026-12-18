"""Generate reproducible controlled degradations from development references."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image

from tools.algorithms.gaussian_noise import gaussian_noise, GAUSSIAN_SIGMA
from tools.algorithms.salt_and_pepper import salt_and_pepper, SALT_AND_PEPPER_FRACTION
from tools.algorithms.uneven_illumination import uneven_illumination, ILLUMINATION_MIN_FACTOR, ILLUMINATION_MAX_FACTOR
from tools.algorithms.gaussian_blur import gaussian_blur, BLUR_RADIUS


ROOT = Path(__file__).resolve().parents[1]
SOURCE_MANIFEST = ROOT / "data" / "source_manifest.csv"
OUTPUT_ROOT = ROOT / "outputs" / "degradations" / "development"
OUTPUT_MANIFEST = ROOT / "outputs" / "degradation_manifest.csv"

BASE_SEED = 20261210


def stable_seed(source_group: str, degradation: str) -> int:
    key = f"{BASE_SEED}|{source_group}|{degradation}".encode("utf-8")
    return int.from_bytes(hashlib.sha256(key).digest()[:4], "big")


def make_variants(image: Image.Image, source_group: str) -> list[tuple[str, int, dict, Image.Image]]:
    gray = image.convert("L")
    array = np.asarray(gray, dtype=np.uint8)
    variants = []

    seed = stable_seed(source_group, "gaussian_noise")
    variants.append((
        "gaussian_noise",
        seed,
        {"sigma": GAUSSIAN_SIGMA},
        Image.fromarray(gaussian_noise(array, seed)),
    ))

    seed = stable_seed(source_group, "salt_and_pepper")
    variants.append((
        "salt_and_pepper",
        seed,
        {"fraction": SALT_AND_PEPPER_FRACTION, "salt_fraction": 0.5},
        Image.fromarray(salt_and_pepper(array, seed)),
    ))

    variants.append((
        "uneven_illumination",
        stable_seed(source_group, "uneven_illumination"),
        {
            "direction": "left_to_right",
            "min_factor": ILLUMINATION_MIN_FACTOR,
            "max_factor": ILLUMINATION_MAX_FACTOR,
        },
        Image.fromarray(uneven_illumination(array)),
    ))

    variants.append((
        "blur",
        stable_seed(source_group, "blur"),
        {"gaussian_radius_pixels": BLUR_RADIUS},
        gaussian_blur(gray),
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
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kind", choices=["all", "gaussian_noise", "salt_and_pepper", "uneven_illumination", "blur"], default="all", help="Degradation to generate (default: all).")
    args = parser.parse_args()
    references = development_references()
    if not references:
        raise SystemExit("No clean development references were found in data/source_manifest.csv")

    OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
    manifest_rows = []
    if args.kind != "all" and OUTPUT_MANIFEST.exists():
        with OUTPUT_MANIFEST.open(newline="", encoding="utf-8") as stream:
            manifest_rows = [r for r in csv.DictReader(stream) if r["degradation"] != args.kind]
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
                if args.kind != "all" and degradation != args.kind:
                    continue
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

    print(f"Manifest contains {len(manifest_rows)} variants; processed {len(references)} clean development references ({args.kind}).")
    print(f"Output directory: {OUTPUT_ROOT.relative_to(ROOT).as_posix()}")
    print(f"Settings manifest: {OUTPUT_MANIFEST.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
