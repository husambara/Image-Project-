"""Compare grayscale intensity transformations on development images."""

import argparse
import csv
import hashlib
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

from tools.algorithms.contrast_stretch import contrast_stretch
from tools.algorithms.gamma_transform import gamma_transform
from tools.algorithms.histogram import histogram
from tools.algorithms.histogram_equalization import histogram_equalization
from tools.algorithms.intensity_range import intensity_range

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "outputs/intensity"
CLASSES = {"low_light", "low_contrast", "uneven_illumination"}
DEFAULT_GAMMAS = (0.5, 1.0, 2.0)


def development_examples():
    with (ROOT / "data/source_manifest.csv").open(newline="", encoding="utf-8") as stream:
        return [
            ROOT / row["file"]
            for row in csv.DictReader(stream)
            if row["split"] == "development" and row["preliminary_class"] in CLASSES
        ]


def save_comparison(path, original, result, label, folder):
    before, after = histogram(original), histogram(result)
    np.savetxt(folder / "histogram.csv", np.column_stack((np.arange(256), before, after)),
               fmt="%d", delimiter=",", header="intensity,before,after", comments="")
    fig, axes = plt.subplots(2, 2, figsize=(9, 6), layout="constrained")
    for column, (pixels, counts, title) in enumerate(
        [(original, before, "Original"), (result, after, label)]
    ):
        axes[0, column].imshow(pixels, cmap="gray", vmin=0, vmax=255)
        axes[0, column].set_title(title)
        axes[0, column].axis("off")
        axes[1, column].bar(np.arange(256), counts, width=1)
        axes[1, column].set(xlim=(-0.5, 255.5), ylim=(0, 1.05 * max(before.max(), after.max())),
                            xlabel="Intensity", ylabel="Pixel count")
    fig.suptitle(path.name)
    fig.savefig(folder / "comparison.png", dpi=125)
    plt.close(fig)


def process(path, method, gammas):
    with Image.open(path) as image:
        original = np.asarray(image.convert("L"))
    source = path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else path.as_posix()
    identity = hashlib.sha256(source.encode("utf-8")).hexdigest()[:8]
    base = OUTPUT / f"{path.stem}_{identity}"
    before = intensity_range(original)
    operations = []
    if method in ("all", "gamma"):
        operations.extend((f"gamma_{g}", f"Gamma = {g}", gamma_transform(original, g))
                          for g in gammas)
    if method in ("all", "contrast"):
        operations.append(("contrast_stretch", "Contrast stretching", contrast_stretch(original)))
    if method in ("all", "equalize"):
        operations.append(("histogram_equalization", "Histogram equalization", histogram_equalization(original)))
    for name, label, result in operations:
        folder = base / name
        folder.mkdir(parents=True, exist_ok=True)
        Image.fromarray(result).save(folder / "result.png")
        save_comparison(path, original, result, label, folder)
        after = intensity_range(result)
        yield {
            "source": source, "operation": name,
            "before_min": before["minimum"], "before_max": before["maximum"],
            "after_min": after["minimum"], "after_max": after["maximum"],
            "before_mean": round(float(original.mean()), 3),
            "after_mean": round(float(result.mean()), 3),
            "result": (folder / "result.png").relative_to(ROOT).as_posix(),
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", type=Path, help="One image instead of the development examples.")
    parser.add_argument("--method", choices=("all", "gamma", "contrast", "equalize"), default="all")
    parser.add_argument("--gamma", type=float, nargs="+", help="One or more positive gamma values.")
    args = parser.parse_args()
    gammas = tuple(dict.fromkeys(args.gamma or DEFAULT_GAMMAS))
    if args.gamma and args.method not in ("all", "gamma"):
        parser.error("--gamma applies to gamma transformation only.")
    if any(not math.isfinite(g) or g <= 0 for g in gammas):
        parser.error("--gamma values must be finite and greater than zero.")
    paths = [args.image.resolve()] if args.image else development_examples()
    if not paths:
        parser.error("No matching development images in the source manifest.")
    rows = []
    for path in paths:
        try:
            rows.extend(process(path, args.method, gammas))
        except (OSError, ValueError) as error:
            parser.exit(1, f"Cannot process {path}: {error}\n")
    summary = OUTPUT / ("summary.csv" if args.image is None and args.method == "all"
                        and args.gamma is None else "summary_selected.csv")
    with summary.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Processed {len(paths)} images and saved {len(rows)} results.")
    print(summary.relative_to(ROOT))


if __name__ == "__main__":
    main()

