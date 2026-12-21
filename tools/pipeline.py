"""Run one classical filter or the frozen enhancement pipeline on a grayscale image."""
import argparse
import json
from pathlib import Path
import numpy as np
from PIL import Image

from tools.algorithms.gamma_transform import gamma_transform
from tools.algorithms.contrast_stretch import contrast_stretch
from tools.algorithms.histogram_equalization import histogram_equalization
from tools.algorithms.spatial_filters import mean_filter, median_filter, gaussian_filter, as_uint8
from tools.algorithms.frequency_filters import ideal_filter, signed_display

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "outputs/experiments/frozen_pipeline.json"
METHODS = ("gamma", "contrast", "equalize", "mean", "median", "gaussian", "lowpass", "highpass", "pipeline")


def load_gray(path):
    with Image.open(path) as image:
        return np.array(image.convert("L"), dtype=np.uint8)


def read_config():
    if not CONFIG.exists():
        raise ValueError("No frozen pipeline; run python -m tools.run_experiments first.")
    return json.loads(CONFIG.read_text(encoding="utf-8"))


def run_operation(image, method, gamma=0.5, size=3, sigma=0.8, cutoff=0.1):
    if method == "gamma":
        return gamma_transform(image, gamma), {}
    if method == "contrast":
        return contrast_stretch(image), {}
    if method == "equalize":
        return histogram_equalization(image), {}
    if method == "mean":
        raw = mean_filter(image, size)
        return as_uint8(raw), {"raw": raw}
    if method == "median":
        raw = median_filter(image, size)
        return as_uint8(raw), {"raw": raw}
    if method == "gaussian":
        raw = gaussian_filter(image, size, sigma)
        return as_uint8(raw), {"raw": raw}
    if method in ("lowpass", "highpass"):
        raw, before, after, mask = ideal_filter(image, cutoff, method == "highpass")
        display = signed_display(raw) if method == "highpass" else as_uint8(raw)
        return display, {"raw": raw, "spectrum_before": before,
                         "spectrum_after": after, "mask": mask}
    raise ValueError("Unknown operation: " + method)


def process_pipeline(image, config):
    current = image.copy()
    stages = []
    for index, stage in enumerate(config["stages"], 1):
        params = {k:v for k,v in stage.items() if k != "method"}
        current, info = run_operation(current, stage["method"], **params)
        stages.append((f"{index:02d}_{stage['method']}", current, info))
    return current, stages


def process(image, method, **params):
    if method == "pipeline":
        return process_pipeline(image, read_config())
    result, info = run_operation(image, method, **params)
    return result, [(method, result, info)]


def save_run(folder, image, result, stages, settings):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    Image.fromarray(image).save(folder / "original.png")
    Image.fromarray(result).save(folder / "result.png")
    for name, result_stage, info in stages:
        sub = folder / name
        sub.mkdir(exist_ok=True)
        Image.fromarray(result_stage).save(sub / "result.png")
        for key, array in info.items():
            np.save(sub / f"{key}.npy", array)
        if "spectrum_before" in info:
            fig, ax = plt.subplots(1, 2, figsize=(8, 4), layout="constrained")
            vmax = max(info["spectrum_before"].max(), info["spectrum_after"].max())
            for a, key, title in zip(ax, ("spectrum_before", "spectrum_after"), ("Before", "After")):
                a.imshow(info[key], cmap="gray", vmin=0, vmax=vmax)
                a.set_title(title + " log(1+|DFT|)")
                a.axis("off")
            fig.savefig(sub / "spectrum.png", dpi=120)
            plt.close(fig)
    fig, ax = plt.subplots(1, 2, figsize=(9, 3), layout="constrained")
    counts = [np.bincount(a.ravel(), minlength=256) for a in (image, result)]
    ymax = max(x.max() for x in counts)*1.05
    for a, c, title in zip(ax, counts, ("Input", "Result")):
        a.bar(np.arange(256), c, color="#396f92", width=1)
        a.set(title=title, xlabel="Intensity", ylabel="Count", xlim=(-0.5,255.5), ylim=(0,ymax))
    fig.savefig(folder / "histograms.png", dpi=120)
    plt.close(fig)
    (folder / "settings.json").write_text(json.dumps(settings, indent=2), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("--method", choices=METHODS, default="pipeline")
    parser.add_argument("--gamma", type=float, default=0.5)
    parser.add_argument("--size", type=int, default=3)
    parser.add_argument("--sigma", type=float, default=0.8)
    parser.add_argument("--cutoff", type=float, default=0.1)
    parser.add_argument("--output", type=Path, default=ROOT / "outputs/manual")
    args = parser.parse_args()
    params = {k:getattr(args,k) for k in ("gamma","size","sigma","cutoff")}
    try:
        image = load_gray(args.image)
        result, stages = process(image, args.method, **params)
        settings = {"method":args.method,"image":str(args.image),**params}
        if args.method == "pipeline":
            settings["frozen_config"] = read_config()
        save_run(args.output, image, result, stages, settings)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Error: {exc}\n")
    print("Saved results:", args.output)


if __name__ == "__main__":
    main()
