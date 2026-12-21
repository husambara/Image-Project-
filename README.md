# Robust Image Enhancement and Restoration System

Digital Image Processing | An-Najah National University

Classical grayscale enhancement with independent NumPy algorithms, OpenCV numerical references, FFT ideal filters, controlled experiments, a frozen pipeline, a Tkinter interface, and reproducible CLI output. No trained enhancement model is used.

## Current submission status

**Implemented project; source-image count completed. Student submission review remains.** Original teammate baseline: [ec95e9b](https://github.com/husambara/Image-Project-/commit/ec95e9b79deddee28e5ba82db1b749dc1798fb5d).
- All processing algorithms, test scripts, CLI, GUI implementation, experiments, and draft technical report are included.
- The dataset now has 32 image files from 30 distinct source groups (20 development, 10 test). Two documented, publicly reusable document sources were added to development: a historical print scan (clean reference) and a low-contrast handwritten text photograph (no clean reference). The 30 original supplied files are preserved. A per-file reverse-image investigation identified 17 matching online appearances, 2 underlying test images, 2 unconfirmed candidates and 9 unresolved files; acquisition and redistribution permissions still need confirmation. See [DATASET_AUDIT.md](DATASET_AUDIT.md#reverse-image-source-investigation--21-december-2026). Source classifications are visual and provisional.
- Existing held-out groups remain unchanged. Four clean development references generate 20 controlled variants; four clean test references generate five variants each. Six supplied unreferenced test cases have qualitative results, not invented PSNR/SSIM.
- The B sequence was frozen from development before testing; the expanded development comparison retained the same order and settings. The original test set was previously evaluated, so the updated evaluation repeats the fixed test for reproducibility rather than claiming new blind results. Its mean held-out scores are worse than the degraded baseline overall; it helps some noisy and dim cases but does not restore lost/clipped details. Do not treat visual improvement as guaranteed. Individual methods remain available for appropriate degradations.
- Tkinter code imports and processing/save routines have been exercised through the shared CLI. A live window requires a desktop; test the GUI on Windows before submission.
- The report and contribution statement include both students’ names, IDs, assigned contributions and AI assistance disclosure; both students must review them before submission.

## تشغيل تحليل الصور

من جذر المشروع، ثبّت الاعتماديات ثم شغّل تحليل صور التطوير.

```powershell
python -m pip install -r requirements.txt
python -m tools.analyze_images
```

## Install (Windows PowerShell)

Clone the repository (or open its existing local copy), open the root folder in VS Code, then:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest tools.verify_image_analysis tools.verify_algorithms -v
python app.py
```

If PowerShell blocks activation, use Command Prompt with `.venv\Scripts\activate.bat`, or run `.venv\Scripts\python.exe` directly. Tkinter is included in the standard Windows Python installer. The GUI uses Pillow/Tkinter, so headless OpenCV is sufficient.

## Run from command line

```powershell
python -m tools.pipeline data/source_images/Dark2.png --method gamma --gamma 0.5 --output outputs/my_gamma
python -m tools.pipeline data/source_images/Dark2.png --method mean --size 3 --output outputs/my_mean
python -m tools.pipeline data/source_images/Dark2.png --method highpass --cutoff 0.10 --output outputs/my_highpass
python -m tools.pipeline data/source_images/Dark2.png --method pipeline --output outputs/my_pipeline
```

Methods: gamma, contrast, equalize, mean, median, gaussian, lowpass, highpass, pipeline. Change kernel with --size, Gaussian sigma with --sigma, and cutoff ratio with --cutoff. Saved high-pass display is signed around gray 128; raw response is saved as .npy, as are spectra and masks. Saved low-pass raw arrays retain ringing and out-of-range values. The GUI lets the user save all intermediates and settings.

## Reproduce experiments

```powershell
python -m tools.generate_degradations
python -m tools.analyze_images
python -m tools.transform_intensities
python -m tools.run_experiments --phase development
python -m tools.run_experiments --phase evaluation
python -m tools.build_report
```

The controlled experiment unit is a distinct source group. Resize the clean reference proportionally to max 512 pixels BEFORE generating experimental variants. Full-size original image files are unchanged. Metrics use the matched working-resolution reference and data_range=255. Runtime is median of three processing calls, excluding file I/O and plots. FFT cutoff ratio is relative to the smaller image dimension. Before/after histograms and spectra use common scales. Follow the fixed held-out split; avoid selecting settings from these results. The configuration stores a line-ending-normalized manifest hash and evaluation stores its configuration hash. The CSVs, frozen configuration, representative comparison charts, and report are checked in. Regenerate all per-image pairs, intermediate images and raw FFT arrays with the commands above.

The original generator produces four degradation types on full-size development references. The experiment runner creates reproducible matched working-resolution reference pairs; it also adds controlled low contrast specifically to support experiment 1, without counting any derived images as extra sources.

## Files

- tools/algorithms/: independent enhancement and analysis functions
- tools/pipeline.py: shared processing and output saving, CLI
- app.py: GUI
- tools/run_experiments.py: experiment and evaluation runner
- tools/verify_algorithms.py and tools/verify_image_analysis.py: unit tests
- data/source_manifest.csv: fixed source group split and clean-reference flags
- data/domain_audit.csv: visual domain classification and new-source notes
- outputs/experiments/: result CSVs, pair manifests, plots, and frozen config; regenerate complete per-image outputs and raw spectra locally
- report/Technical_Report.pdf: nine-page draft made from actual experiment outputs
- EXPERIMENT_LOG.md: procedure, results, limitations, and review checklist
- CONTRIBUTION_STATEMENT.md: recorded student contributions and AI disclosure
Original teammate work is preserved in the Git commit history. Experiments and generated intermediate files can be reproduced locally using the commands above.
