"""Reproduce controlled experiments, freeze on development, then evaluate held-out data.

All quantitative pairs are 8-bit grayscale, resized proportionally to at most
512 pixels on the longer side BEFORE degradation. No test outcomes select settings.
"""
import argparse
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path
from statistics import median
from time import perf_counter

import cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
from skimage.metrics import peak_signal_noise_ratio, structural_similarity

from tools.pipeline import ROOT, CONFIG, load_gray, process_pipeline, run_operation
from tools.generate_degradations import make_variants, stable_seed
from tools.algorithms.histogram_equalization import histogram_equalization
from tools.algorithms.spatial_filters import (
    mean_filter, mean_kernel, median_filter, gaussian_filter, as_uint8)
from tools.algorithms.frequency_filters import ideal_filter, signed_display

OUT = ROOT / "outputs/experiments"
MAX_SIDE = 512
SIZES = (3, 5, 7)
SIGMAS = {3: 0.8, 5: 1.2, 7: 1.6}
CUTOFFS = (0.05, 0.10, 0.20)


def manifest_hash(path):
    # Ignore checkout line endings and trailing blank lines, not changes to rows.
    text = Path(path).read_text(encoding="utf-8").rstrip("\n") + "\n"
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def manifest(split):
    with (ROOT / "data/source_manifest.csv").open(newline="", encoding="utf-8") as f:
        return [r for r in csv.DictReader(f) if r["split"] == split]


def working_image(path):
    with Image.open(ROOT / path) as im:
        gray = im.convert("L")
        gray.thumbnail((MAX_SIDE, MAX_SIDE), Image.Resampling.LANCZOS)
        return np.array(gray)


def write_csv(path, rows):
    if not rows:
        raise ValueError(f"No results for {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def save_gray(path, array):
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(array).save(path)


def score(ref, output):
    p = peak_signal_noise_ratio(ref, output, data_range=255)
    win = min(7, ref.shape[0], ref.shape[1])
    if win % 2 == 0:
        win -= 1
    if win < 3:
        raise ValueError("SSIM requires at least a 3x3 image.")
    s = structural_similarity(ref, output, data_range=255, win_size=win)
    return {"psnr_db": float(p), "ssim": float(s)}


def timed(fn, repeats=3):
    times = []
    for _ in range(repeats):
        start = perf_counter()
        result = fn()
        times.append((perf_counter()-start)*1000)
    return result, median(times)


def measurement(group, degradation, method, params, ref, image, runtime):
    return {"group":group,"degradation":degradation,"method":method,
            "parameters":json.dumps(params, sort_keys=True),**score(ref,image),
            "runtime_ms":runtime}


def pairs(split):
    for row in manifest(split):
        if row["clean_reference"].lower() != "true":
            continue
        group = row["source_group"]
        ref = working_image(row["file"])
        folder = OUT / "pairs" / split / group
        save_gray(folder/"reference.png", ref)
        variants = [(name,seed,params,np.array(im)) for name,seed,params,im
                    in make_variants(Image.fromarray(ref),group)]
        # Extra controlled low contrast for the required intensity comparison.
        variants += [("low_contrast",stable_seed(group,"low_contrast"),
                      {"scale":0.45,"offset":70},as_uint8(.45*ref+70))]
        for name, seed, params, im in variants:
            save_gray(folder/f"{name}.png",im)
            yield group, name, ref, im, {
                "group":group,"source":row["file"],"split":split,
                "degradation":name,"seed":seed,"parameters":json.dumps(params,sort_keys=True),
                "reference":str((folder/"reference.png").relative_to(ROOT)),
                "degraded":str((folder/f"{name}.png").relative_to(ROOT)),
                "width":ref.shape[1],"height":ref.shape[0]}


def avg(rows, keys):
    groups = defaultdict(list)
    for r in rows:
        groups[tuple(r[k] for k in keys)].append(r)
    result=[]
    for key, values in sorted(groups.items()):
        item=dict(zip(keys,key))
        item.update(n=len(values),mean_psnr_db=float(np.mean([v["psnr_db"] for v in values])),
                    mean_ssim=float(np.mean([v["ssim"] for v in values])),
                    median_runtime_ms=float(np.median([v["runtime_ms"] for v in values])))
        result.append(item)
    return result


def montage(path, arrays, titles, cols=3):
    rows = (len(arrays)+cols-1)//cols
    fig, axes = plt.subplots(rows, cols, figsize=(3.0*cols, 2.4*rows),
                             squeeze=False, layout="constrained")
    for ax,a,title in zip(axes.flat, arrays, titles):
        ax.imshow(a,cmap="gray",vmin=0,vmax=255)
        ax.set_title(title, fontsize=10)
        ax.axis("off")
    for ax in list(axes.flat)[len(arrays):]:
        ax.axis("off")
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path,dpi=120)
    plt.close(fig)


def hist_montage(path, original, outputs):
    fig, axes = plt.subplots(2,len(outputs)+1,figsize=(3*(len(outputs)+1),4.5),layout="constrained")
    images=[("Degraded",original)]+outputs
    counts=[np.bincount(a.ravel(), minlength=256) for _,a in images]
    ymax=max(c.max() for c in counts)
    for i,((title,a),count) in enumerate(zip(images,counts)):
        axes[0,i].imshow(a,cmap="gray",vmin=0,vmax=255)
        axes[0,i].set_title(title)
        axes[0,i].axis("off")
        axes[1,i].bar(np.arange(256),count,width=1,color="#396f92")
        axes[1,i].set(xlim=(0,255),ylim=(0,1.05*ymax),xlabel="Intensity")
        if i==0:
            axes[1,i].set_ylabel("Pixel count")
    fig.savefig(path,dpi=120)
    plt.close(fig)


def visual_stats(im):
    a = im.astype(float)
    edge = (np.abs(np.diff(a,axis=0)).mean() + np.abs(np.diff(a,axis=1)).mean())/2
    return {"min":int(im.min()),"max":int(im.max()),"mean":float(a.mean()),
            "std":float(a.std()),"mean_abs_neighbor_difference":float(edge),
            "black_pct":float((im==0).mean()*100),"white_pct":float((im==255).mean()*100)}


def development():
    OUT.mkdir(parents=True, exist_ok=True)
    dev=list(pairs("development"))
    write_csv(OUT/"development_pairs.csv",[r[4] for r in dev])
    reference_checks=[]
    intensity=[]; spatial=[]; frequency=[]; orders=[]; real_intensity=[]
    intensity_methods=[("gamma_0.5","gamma",{"gamma":0.5}),
                       ("gamma_1.0","gamma",{"gamma":1.0}),
                       ("gamma_2.0","gamma",{"gamma":2.0}),
                       ("contrast","contrast",{}),("equalize","equalize",{})]
    configs={
        "A":[{"method":"median","size":3},{"method":"gaussian","size":3,"sigma":0.8},{"method":"gamma","gamma":0.5}],
        "B":[{"method":"gamma","gamma":0.5},{"method":"median","size":3},{"method":"gaussian","size":3,"sigma":0.8}],
        "C":[{"method":"median","size":3},{"method":"gamma","gamma":0.5},{"method":"gaussian","size":3,"sigma":0.8}]
    }
    chosen_examples = set()
    # Experiment 1: controlled low contrast/uneven illumination with true references.
    # Experiments 2 and 3: two noise types, all required filters/settings.
    for group,kind,ref,bad,_ in dev:
        print("Development",group,kind,flush=True)
        if kind in ("low_contrast","uneven_illumination"):
            intensity.append(measurement(group,kind,"baseline",{},ref,bad,0))
            results=[]
            for label,method,params in intensity_methods:
                (out,_),ms=timed(lambda:run_operation(bad,method,**params))
                intensity.append(measurement(group,kind,label,params,ref,out,ms))
                results.append((label,out))
            if kind not in chosen_examples:
                hist_montage(OUT/f"example_intensity_{kind}.png",bad,results)
                chosen_examples.add(kind)
        # compare from scratch to reference with matched settings, including boundaries
        manual=histogram_equalization(bad)
        expected=cv2.equalizeHist(bad)
        error=np.abs(manual.astype(int)-expected.astype(int))
        reference_checks.append({"group":group,"degradation":kind,"operation":"equalize","size":"",
                                 "sigma":"","max_abs_error":float(error.max()),"mean_abs_error":float(error.mean()),
                                 "pass":bool(error.max()<=1)})
        if kind in ("gaussian_noise","salt_and_pepper"):
            spatial.append(measurement(group,kind,"baseline",{},ref,bad,0))
            frequency.append(measurement(group,kind,"baseline",{},ref,bad,0))
            examples=[ref,bad]; titles=["Reference",kind]
            for size in SIZES:
                for method,params in [("mean",{"size":size}),("median",{"size":size}),("gaussian",{"size":size,"sigma":SIGMAS[size]})]:
                    (out,info),ms=timed(lambda:run_operation(bad,method,**params))
                    spatial.append(measurement(group,kind,method,params,ref,out,ms))
                    raw=info["raw"]
                    if method=="mean":
                        expected=cv2.filter2D(bad.astype(float),-1,mean_kernel(size),borderType=cv2.BORDER_REPLICATE)
                    elif method=="median":
                        expected=cv2.medianBlur(bad,size).astype(float)
                    else:
                        expected=cv2.GaussianBlur(bad.astype(float),(size,size),SIGMAS[size],borderType=cv2.BORDER_REPLICATE)
                    error=np.abs(raw-expected)
                    reference_checks.append({"group":group,"degradation":kind,"operation":method,
                                             "size":size,"sigma":params.get("sigma",""),
                                             "max_abs_error":float(error.max()),"mean_abs_error":float(error.mean()),
                                             "pass":bool(error.max()<1e-8)})
                    if method in ("mean","gaussian"):
                        frequency.append(measurement(group,kind,method,params,ref,out,ms))
                    if size==3:
                        examples.append(out);titles.append(method+" 3x3")
            for cutoff in CUTOFFS:
                (out,info),ms=timed(lambda:run_operation(bad,"lowpass",cutoff=cutoff))
                frequency.append(measurement(group,kind,"lowpass",{"cutoff":cutoff},ref,out,ms))
                examples.append(out);titles.append(f"LPF {cutoff}")
            if kind+"_spatial" not in chosen_examples:
                montage(OUT/f"example_filters_{kind}.png",examples,titles,4)
                chosen_examples.add(kind+"_spatial")
        # Experiment 4: identical parameters, different order.
        orders.append(measurement(group,kind,"baseline",{},ref,bad,0))
        order_results=[]
        for name,stages in configs.items():
            (out,_),ms=timed(lambda:process_pipeline(bad,{"stages":stages}))
            orders.append(measurement(group,kind,name,{"stages":stages},ref,out,ms))
            order_results.append(out)
        if kind=="uneven_illumination" and "orders" not in chosen_examples:
            montage(OUT/"example_orders.png",[ref,bad]+order_results,
                    ["Reference","Degraded","A","B","C"],3)
            chosen_examples.add("orders")
    # Document actual-source examples separately; no reference-based score.
    for row in manifest("development"):
        if row["preliminary_class"] not in {"low_light","low_contrast","uneven_illumination"}:
            continue
        im=working_image(row["file"])
        for label,method,params in intensity_methods:
            (out,_),ms=timed(lambda:run_operation(im,method,**params))
            real_intensity.append({"group":row["source_group"],"image":row["file"],"method":label,
                                   **{"before_"+k:v for k,v in visual_stats(im).items()},
                                   **{"after_"+k:v for k,v in visual_stats(out).items()},"runtime_ms":ms})
        if row["preliminary_class"]+"_real" not in chosen_examples:
            variants=[(label,run_operation(im,method,**params)[0]) for label,method,params in intensity_methods]
            hist_montage(OUT/f"real_intensity_{row['preliminary_class']}.png",im,variants)
            chosen_examples.add(row["preliminary_class"]+"_real")
    write_csv(OUT/"experiment1_intensity.csv",intensity)
    write_csv(OUT/"experiment1_summary.csv",avg(intensity,["degradation","method"]))
    write_csv(OUT/"experiment1_real_visual_stats.csv",real_intensity)
    write_csv(OUT/"experiment2_spatial.csv",spatial)
    write_csv(OUT/"experiment2_summary.csv",avg(spatial,["degradation","method","parameters"]))
    write_csv(OUT/"experiment3_frequency.csv",frequency)
    write_csv(OUT/"experiment3_summary.csv",avg(frequency,["degradation","method","parameters"]))
    write_csv(OUT/"experiment4_orders.csv",orders)
    order_summary=avg(orders,["method"])
    write_csv(OUT/"experiment4_summary.csv",order_summary)
    write_csv(OUT/"reference_comparison.csv",reference_checks)
    if not all(r["pass"] for r in reference_checks):
        raise RuntimeError("Reference comparison failed. Inspect CSV before freezing.")
    # LPF/HPF on a representative development source; retain signed response and mask.
    sample=working_image(next(r["file"] for r in manifest("development") if r["preliminary_class"]=="uneven_illumination"))
    for cutoff in CUTOFFS:
        for method in ("lowpass","highpass"):
            out,info=run_operation(sample,method,cutoff=cutoff)
            folder=OUT/"spectra"/f"{method}_{cutoff:.2f}"
            save_gray(folder/"input.png",sample)
            save_gray(folder/"result.png",out)
            for key,array in info.items():
                np.save(folder/(key+".npy"),array)
            fig,axes=plt.subplots(1,3,figsize=(9,3),layout="constrained")
            vmax=max(info["spectrum_before"].max(),info["spectrum_after"].max())
            for ax,key,title in zip(axes,("spectrum_before","mask","spectrum_after"),("Centered magnitude","Mask","Filtered magnitude")):
                ax.imshow(info[key],cmap="gray",vmin=0,vmax=1 if key=="mask" else vmax)
                ax.set_title(title);ax.axis("off")
            fig.savefig(folder/"spectrum.png",dpi=120);plt.close(fig)
    step=np.zeros((128,128),np.uint8);step[:,64:]=255
    fig,ax=plt.subplots(figsize=(8,3),layout="constrained")
    ax.plot(step[64],label="Input",color="black",linestyle="--")
    for cutoff in CUTOFFS:
        raw,*_=ideal_filter(step,cutoff)
        ax.plot(raw[64],label=f"LPF {cutoff}")
    ax.set(xlabel="Column",ylabel="Signed intensity",title="Ideal cutoff ringing on a step edge")
    ax.legend();fig.savefig(OUT/"ringing.png",dpi=140);plt.close(fig)
    best=max((r for r in order_summary if r["method"] in configs),
             key=lambda r:(r["mean_ssim"],r["mean_psnr_db"]))
    frozen={"selected_order":best["method"],"stages":configs[best["method"]],
            "selection":"Highest mean development SSIM among A/B/C, then PSNR. No test scores used.",
            "development_result":best,"max_experiment_side":MAX_SIDE,
            "source_manifest_sha256":manifest_hash(ROOT/"data/source_manifest.csv")}
    CONFIG.write_text(json.dumps(frozen,indent=2),encoding="utf-8")
    print("Frozen:",best,flush=True)


def evaluate():
    if not CONFIG.exists():
        raise ValueError("Freeze the development pipeline first.")
    config=json.loads(CONFIG.read_text())
    digest=manifest_hash(ROOT/"data/source_manifest.csv")
    if digest != config["source_manifest_sha256"]:
        raise ValueError("Manifest changed since freezing. Use a new documented development run.")
    config_hash=hashlib.sha256(CONFIG.read_bytes()).hexdigest()
    write=[]; pair_rows=[]; visual=[]; montage_arrays=[]; montage_titles=[]
    selected=OUT/"evaluation"
    for group,kind,ref,bad,pair in pairs("test"):
        print("Test",group,kind,flush=True)
        pair_rows.append(pair)
        (out,stages),ms=timed(lambda:process_pipeline(bad,config),3)
        entry={"group":group,"degradation":kind,**{"input_"+k:v for k,v in score(ref,bad).items()},
               **{"output_"+k:v for k,v in score(ref,out).items()},"median_runtime_ms":ms}
        write.append(entry)
        sub=selected/group/kind
        save_gray(sub/"result.png",out)
        for name,im,_ in stages:
            save_gray(sub/(name+".png"),im)
        if group==next(r["source_group"] for r in manifest("test") if r["clean_reference"]=="true"):
            montage(sub/"comparison.png",[ref,bad,out],["Reference",kind,"Final output"],3)
    for row in manifest("test"):
        if row["clean_reference"].lower()=="true":
            continue
        image=working_image(row["file"])
        (out,stages),ms=timed(lambda:process_pipeline(image,config),3)
        sub=selected/row["source_group"]/"unreferenced"
        save_gray(sub/"input.png",image);save_gray(sub/"result.png",out)
        for name,im,_ in stages:
            save_gray(sub/(name+".png"),im)
        montage(sub/"comparison.png",[image,out],["Input","Final output"],2)
        record={"group":row["source_group"],"image":row["file"],"class":row["preliminary_class"],
                **{"input_"+k:v for k,v in visual_stats(image).items()},
                **{"output_"+k:v for k,v in visual_stats(out).items()},
                "median_runtime_ms":ms,"reference_scores":"not_applicable"}
        visual.append(record)
        montage_arrays.extend([image,out]);montage_titles.extend([row["source_group"]+" before",row["source_group"]+" after"])
    write_csv(OUT/"test_pairs.csv",pair_rows)
    write_csv(OUT/"experiment5_reference_scores.csv",write)
    write_csv(OUT/"experiment5_unreferenced_stats.csv",visual)
    montage(OUT/"test_real_comparison.png",montage_arrays,montage_titles,2)
    (OUT/"evaluation_config_sha256.txt").write_text(config_hash+"\n")
    print("Evaluated",len(write),"paired cases and",len(visual),"unreferenced cases.")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase",choices=("development","evaluation","all"),default="all")
    args=parser.parse_args()
    if args.phase in ("development","all"):development()
    if args.phase in ("evaluation","all"):evaluate()


if __name__=="__main__":
    main()
