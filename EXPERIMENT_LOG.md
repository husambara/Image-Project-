# Experiment log

## Original repository

- Commit `94cad4b`: Initial commit.
- Commit `aaac047`: Source images.
- Commit `15fdf5f`: Merge.
- Commit `ec6faa4`: Staged degradation workflow.
- Commit `ec95e9b`: Image tools and intensity transformations (includes contrast stretch).
- Original remote: https://github.com/husambara/Image-Project-/commits/main/
- 30 source image blobs were copied and checked against the GitHub blob SHA; the source manifest lists 28 distinct source groups, with 18 development and 10 test. Provenance is not recorded.

## Continuation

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

- [ ] Supply two additional distinct source images (prefer clean documents), record all actual sources/permissions, and resolve provenance of suspected degraded examples.
- [ ] Confirm dataset audit and contribution statement. Do not use the existing test outcomes for further tuning. If additional development sources change the frozen configuration, retain this original evaluation as an initial run and obtain untouched evaluation sources for a newly finalized evaluation.
- [ ] Run GUI on target desktop, test opening an unseen image, changing parameters, saving outputs and displaying spectra.
- [ ] Fill names/IDs/contributions; verify every reported result; disclose AI assistance.
- The continuation is intended as a non-destructive commit on top of the original teammate baseline.
