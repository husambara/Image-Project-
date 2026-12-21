"""Save grayscale histograms, intensity ranges and pixel neighborhoods."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

from tools.algorithms.histogram import histogram
from tools.algorithms.intensity_range import intensity_range
from tools.algorithms.pixel_neighborhood import pixel_neighborhood, intensity_adjacency

ROOT = Path(__file__).resolve().parents[1]


def development_images():
    with (ROOT / "data/source_manifest.csv").open(newline="", encoding="utf-8") as stream:
        return [ROOT / r["file"] for r in csv.DictReader(stream) if r["split"] == "development"]


def analyze(path: Path, output: Path, row=None, column=None):
    with Image.open(path) as image:
        gray = np.asarray(image.convert("L"))
    r = gray.shape[0] // 2 if row is None else row
    c = gray.shape[1] // 2 if column is None else column
    neighborhood = pixel_neighborhood(gray, r, c)
    counts = histogram(gray)
    center = int(gray[r, c])
    adjacency = intensity_adjacency(gray, r, c, range(max(0, center - 15), min(255, center + 15) + 1))
    identity = hashlib.sha256(str(path.resolve()).encode()).hexdigest()[:8]
    folder = output / (path.stem + "_" + identity)
    folder.mkdir(parents=True, exist_ok=True)
    np.savetxt(folder / "histogram.csv", np.column_stack((np.arange(256), counts)),
               delimiter=",", header="intensity,count", comments="", fmt="%d")
    report = {"source": str(path.resolve()), "mode": "L", "width": gray.shape[1],
              "height": gray.shape[0], **intensity_range(gray), **neighborhood, **adjacency}
    (folder / "analysis.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    fig, ax = plt.subplots(figsize=(8, 3))
    ax.bar(np.arange(256), counts, width=1)
    ax.set(xlabel="Grayscale intensity", ylabel="Pixel count", xlim=(-0.5, 255.5), title=path.name)
    fig.tight_layout()
    fig.savefig(folder / "histogram.png", dpi=140)
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(4, 4))
    window = np.array(neighborhood["window"])
    ax.imshow(window, cmap="gray", vmin=0, vmax=255)
    for y, x in np.ndindex(window.shape):
        ax.text(x, y, str(window[y, x]), ha="center", va="center",
                color="white" if window[y, x] < 128 else "black")
    origin = neighborhood["window_origin"]
    ax.set_xticks(range(window.shape[1]), range(origin["column"], origin["column"] + window.shape[1]))
    ax.set_yticks(range(window.shape[0]), range(origin["row"], origin["row"] + window.shape[0]))
    ax.set(xlabel="Column (zero-based)", ylabel="Row (zero-based)", title=f"Neighborhood of ({r}, {c})")
    fig.tight_layout()
    fig.savefig(folder / "neighborhood.png", dpi=140)
    plt.close(fig)
    return folder


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", type=Path, help="One image; otherwise process development originals only.")
    parser.add_argument("--row", type=int, help="Zero-based pixel row (default: center).")
    parser.add_argument("--column", type=int, help="Zero-based pixel column (default: center).")
    args = parser.parse_args()
    paths = [args.image.resolve()] if args.image else development_images()
    for path in paths:
        try:
            folder = analyze(path, ROOT / "outputs/analysis", args.row, args.column)
        except (OSError, ValueError) as error:
            parser.exit(1, f"Cannot analyze {path}: {error}\n")
        print(folder.relative_to(ROOT))
    print(f"Analyzed {len(paths)} images.")


if __name__ == "__main__":
    main()

