# 03 — Exploratory data analysis (EDA)

**Status:** ✅ Done
**Files:** `notebooks/01_eda.ipynb`, `reports/figures/`
**Last updated:** 2026-12-30

## Context
Get to know the data before modeling and produce the README figures. The EDA must also
visually confirm the findings of block [01](01-data-and-data-loader.md) and justify the
preprocessing decisions of block [02](02-acquisition-conditions.md).

## Notebook outline

| Section | Question to answer | Done |
|---|---|---|
| 1. Setup and loading | Which columns does `build_dataframe()` add? | ✅ |
| 2. Spreadsheet overview | Are there wrong types, nulls or inconsistent text? | ✅ |
| 3. Class distribution | Is the dataset balanced overall and per sample? | ✅ |
| 4. Microscope × magnification | Where is data missing? (heatmap) | ✅ |
| 5. Hierarchy sample → ROI → photo → patch | What is the effective size of the dataset? | ✅ |
| 6. Acquisition conditions × phase | Is any setting linked to the phase? | ✅ |
| 7. Images: by phase, same region across 4 settings, same sample across 3 microscopes | Can the phases be told apart by eye? Is grayscale enough? | ✅ |
| 8. Intensity statistics | Does brightness vary more between phases or between microscopes? | ✅ |
| 9. Checking the split | Is the phase ratio similar across the splits? | ✅ |
| 10. Conclusions | — | ✅ |

## Decisions

### D1 — Annotated heatmap for microscope × magnification
- **Decision:** `sns.heatmap(crosstab, annot=True, fmt="d")`.
- **Why:** two categorical variables with counts; the color highlights the combinations with
  no data (100x only on microscope 1) and the imbalance, and `annot` keeps the numbers.
- **Discarded alternative:** grouped bars. Better for comparing values, but the zeros become
  invisible.
- **Status:** Active

### D2 — Input resolution for the 20x experiments
- **Decision:** `image_size=128`, bilinear upscaling (96 → 128), applied in `SteelMicrostructureDataset` and
  `compute_normalization_stats` (both must use the same size).
- **Why:** It gives a 4×4 final feature map and costs only ~1.7× more than 96 (0.5 vs. 0.3 min/epoch). 224, by contrast, costs 1.4 min/epoch. (source: timing of ResNet18 training steps on this CPU, batch 32)
- **Discarded alternatives:** `96`: the 3x3 map is small for Grad-CAM, and scale is more different from ImageNet pre-training. `224`: costs ~2.8× more than 128, for a gain that the ablation can test later.
- **Status:** Active

## Findings
Source: `notebooks/01_eda.ipynb` (section in parentheses). Figures in `reports/figures/`.

- **Small effective dataset** (3, 5): 5,327 patches, but only 20 samples and 1,967 physical
  regions. 14 of the 20 samples contain a single phase; only A, B, M, N, O and T have both.
- **Resolution** (4): 20x patches are 96 px; 50x and 100x patches are 256 px. 100x exists
  only on microscope 1 (`microscope_x_magnification.png`).
- **Settings are not linked to the phase** (6), but **the microscopes share no setting**:
  microscope 0 uses high/low aperture × DLF/no filter; microscope 1 a single medium aperture,
  no filter; microscope 2 low/medium/high aperture, high/low exposure and DIC at 50x.
- **The setting changes the appearance more than the phase** (7b): low aperture almost
  erases the microstructure; the filter shifts the color (`same_region_settings.png`).
- **The microscopes differ in texture and noise** (7c): microscope 1 is grainy and
  saturated, microscope 2 grayish (`same_sample_microscopes.png`).
- **Brightness and contrast identify the microscope, not the phase** (8): the range of
  `mean_gray` is 0.114 between microscopes vs. 0.028 between phases (~4×); for `std_gray`,
  0.053 vs. 0.009 (~6×). On microscope 1 the brightness relation between the phases is
  **inverted** (Bainite 0.576 < Martensite 0.607, while microscopes 0 and 2 have
  Bainite > Martensite) (`intensity_microscope_phase.png`).
- **Uneven splits** (9): on the baseline subset (microscope 0, 20x, `seed=42`), train is
  57% Martensite, validation 74% Martensite and test 69% Bainite. Always guessing Bainite
  would score 69% accuracy on the test set.

**Consequences for the next blocks:**
- Metric: **balanced accuracy** (block 01, D3), with grouped cross-validation, because a
  single fixed split is dominated by which 2–3 samples it draws.
- The **intensity-only baseline** (block 04) and `test_cross` (block 07) directly measure the
  brightness shortcut.
- Per-image normalization and CLAHE (block 02, step 4) target exactly the brightness and
  contrast differences found in section 8.

## Open items
- Check whether the two clouds of microscope 0 in the intensity scatter plot are the two
  filters (`FilterHarm`).
- Add the final figures to the README.
