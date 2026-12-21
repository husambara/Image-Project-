# Experiment log

## Original repository

- Commit `94cad4b`: Initial commit.
- Commit `aaac047`: Source images.
- Commit `15fdf5f`: Merge.
- Commit `ec6faa4`: Staged degradation workflow.
- Commit `ec95e9b`: Image tools and intensity transformations (includes contrast stretch).
- Original remote: https://github.com/husambara/Image-Project-/commits/main/
- 30 source image blobs were copied and checked against the GitHub blob SHA; the source manifest lists 28 distinct source groups, with 18 development and 10 test. Provenance is not recorded.

## Initial continuation (before the two-image addition)

1. Preserved source image bytes and the fixed split. Added data/domain_audit.csv from visual review. No source group added yet.
2. Added manual CDF histogram equalization, NumPy convolution with replicate padding, median and Gaussian filters. Compared with OpenCV on matched inputs, parameters and float precision.
3. Added ideal low/high-pass FFT filters, common-scale centered log spectra, signed response export, and a ringing demonstration. Checked DC and LPF+HPF reconstruction.
4. Ran unit tests (see verification.log). Added intensity-set adjacency V to distinguish geometric N4/N8 from adjacency.
5. Created working-resolution development reference pairs with four mandatory degradations plus a deliberate low contrast transform. Seeds and parameters are recorded in development_pairs.csv. Evaluations use paired groups, not independent-image claims.
6. Compared intensity methods (gamma 0.5, 1, 2; contrast; equalization); three spatial kernels (3,5,7), two noise types; spatial versus ideal frequency filtering (cutoff 0.05, 0.10, 0.20). Gaussian sigma was 0.8, 1.2, 1.6 for kernel sizes 3, 5, 7 respectively. A separate design holding sigma constant would be needed to isolate size alone; this comparison varies the paired Gaussian settings.
7. Compared three orders on the same 15 development pairs with identical operations/settings. B and C tied exactly (monotone gamma commutes with a median), B selected by stable A/B/C enumeration. Frozen settings and manifest SHA are in frozen_pipeline.json. Baseline SSIM was higher overall; the selected order is the best of the three planned processing sequences, not a universally improving restoration method.
8. Evaluated frozen B on all ten held-out source groups: 20 synthetic pairs (4 clean references x 5 variants) and 6 unreferenced inputs. No held-out values altered the frozen configuration. Visual review is in visual_review.csv. Observations include lighting improvements on G01, persistent clipping on G06, lost contrast on G11, persistent motion blur on G13/G15, and letter softening in G25. Noise-specific median/Gaussian results on development images are much stronger than a fixed global gamma-plus-smoothing pipeline for some degradations.
9. Added Tkinter interface and shared CLI, verified CLI saves images, intermediates, histograms, raw spectra/response and settings. GUI imports; live graphical verification pending on desktop.

## Reproducibility

Run from root using the README. Actual numerical tables and output settings are in outputs/experiments; report regenerates from these files. For the GitHub merge, the manifest hash was normalized to ignore an extra trailing blank line in the downloaded copy and Windows checkout line endings. No manifest rows, split, frozen stages, numerical scores or images were changed. The recorded configuration hash was updated for the normalized manifest hash only. Per-image pairs and raw spectra are reproduced from the scripts. Scores describe the supplied subset; they are not population estimates. Runtime depends on hardware. No forged source URLs or marks are asserted.

## Remaining before final submission

- [x] Added two distinct document sources to development, G29/G30; recorded source URLs/licenses.
- [x] Investigate all 30 originally supplied files using reverse-image/web search; record evidence and uncertainty in DATASET_AUDIT.md.
- [ ] Confirm acquisition and reuse permissions of the original files, including the 9 unresolved and 2 unconfirmed candidates.
- [ ] Confirm dataset audit and contribution statement. Do not use existing test outcomes for further tuning. The expanded development comparison kept the original frozen order/settings; the repeated fixed test is not a new blind evaluation.
- [ ] Run GUI on target desktop, test opening an unseen image, changing parameters, saving outputs and displaying spectra.
- [x] Record student names, university IDs, assigned contributions, and AI assistance in CONTRIBUTION_STATEMENT.md and the report.
- [ ] Both students must review the contribution statement, verify every reported result, and prepare for individual defense.
- The continuation is intended as a non-destructive commit on top of the original teammate baseline.

## Dataset-completion rerun — 21 December 2026

Added G29, a clean historical document scan (source-binarized), and G30, a real handwritten-text photograph without a clean reference. Source URLs and licenses are detailed in DATASET_AUDIT.md. Original 30 files and all test groups retained unchanged. The expanded development set has 20 distinct groups and four clean references (20 controlled pairs); G30 participates in the unreferenced intensity analysis. No experimental parameters were adjusted using test scores. The earlier run is retained in Git history; the repeated evaluation on the same test set is a reproducibility check, not a newly blinded test.

Validation: 15 unit tests passed; 92 matched reference comparisons passed. Development order B (mean SSIM 0.60655; mean PSNR 13.73318 dB) tied C and remained selected; baseline SSIM 0.68301 exceeds both. Original B stages and held-out paired scores are unchanged (apart from timings). Full-size generation now produces 16 variants (four clean development references x four types). The report is updated to nine pages and includes both new sources.

### Source provenance investigation — 21 December 2026

Reverse-image searches and supporting web searches were conducted for all 30 original image files. The per-file evidence and links are in DATASET_AUDIT.md: 17 matching online appearances, 2 identifiable underlying test images, 2 candidates and 9 unresolved files. The two new licensed document sources remain documented separately. No image, manifest, split, pipeline, numerical result or report was modified. Actual acquisition and redistribution rights still need student confirmation.
