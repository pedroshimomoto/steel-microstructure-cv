# 01 — Data and data loader

**Status:** ✅ Done
**Files:** `src/data_loader.py`
**Last updated:** 2026-12-29

## Context
Before any model, we need to load the metadata, link each spreadsheet row to its image, and
split the data into train, validation and test **without information leakage**.

## Findings in the data
Source: inspection of the `Dataset_Patches_Microscope_Metadata.xlsx` spreadsheet and the
`uv run python src/data_loader.py` self-check.

- **Hierarchy:** physical sample (`SampleIDHarm`, 20) → ROI (`roi_id`) → photo (`ID`, 474) →
  patch (5,327).
- **`ID` is not the sample.** Each `ID` is one photo with a single microscope, magnification
  and setting (aperture, exposure, filter, objective, etching).
- **Every sample appears on all 3 microscopes.** This makes the cross-microscope test possible.
- **Photos of the same ROI have consecutive IDs**, one per setting (e.g. 228–231).
- **Physical regions:** 1,967 in total. 1,112 have 4 versions, 12 have 3 (sample S,
  microscope 2, 50x, with one setting missing) and 843 have 1 (microscope 1, which has one
  setting per magnification).
- **Settings are not correlated with the phase:** ~47% Bainite / 53% Martensite in all of
  them.
- **One file with a mismatched name:** `D_Bainite_1/228_C_Bainite_01.png`, which the
  spreadsheet lists as `228_D_Bainite_01`.

## Decisions

### D1 — Group the splits by `SampleIDHarm`
- **Decision:** no physical sample appears in more than one split.
- **Why:** patches from the same sample share composition, heat treatment, polishing and
  etching. If the same sample is in both train and test, the model can score by
  "recognizing the sample" without learning the phase.
- **Discarded alternatives:**
  - *Split by patch:* direct leakage, because the same patch under another setting would
    land in the test set.
  - *Split by `ID`* (initial proposal): the same physical region, photographed under another
    setting or microscope, would land in both train and test.
- **Status:** Active

### D2 — Physical region key (`region_id`)
- **Decision:** `region_id = roi_id + Phase + PatchID`, where `roi_id` is a run of
  consecutive IDs within (sample, microscope, magnification, `EtchingID`).
- **Why:** it is needed to (a) assert that no region crosses splits and (b) measure the
  consistency of the predictions across settings (block 07).
- **Evidence:** pixel correlation (grayscale images, standardized):

  | Comparison | Mean correlation |
  |---|---|
  | same `PatchID`, different settings, same block | **0.82** |
  | different `PatchID`s | ~0 |
  | same `PatchID`, different blocks of the same sample | ~0.10 |

- **Detail:** the block includes `EtchingID` because, on microscope 1 at 100x, consecutive
  IDs (e.g. 74/75) have different etchings and are not the same area.
- **Status:** Active

### D3 — Stratified, grouped split: 70 / 15 / 15
- **Decision:** `StratifiedGroupKFold` applied twice (first holds out the test set, then the
  validation set), `seed=42`. The fractions are of **samples**, not patches.
- **Why:** keeps the phase ratio as close as possible without breaking the groups.
- **Limitation:** with 20 samples, validation gets 2 and test gets 3. On the baseline
  (microscope 0, 20x), validation has 104 M / 36 B and test has 72 M / 164 B. That is why the
  metrics must be **balanced accuracy / F1**, and the classical baseline will use grouped
  cross-validation.
- **Status:** Active

### D4 — Cross-microscope test with the same samples as the regular test
- **Decision:** `make_cross_microscope_splits()` splits the samples once; `test_cross`
  contains the **same test samples**, photographed by another microscope.
- **Why:** the difference between `test` and `test_cross` isolates the effect of the
  instrument. With different samples, the difference would mix "new sample" and
  "new microscope".
- **Status:** Active

### D5 — Fix the mismatched name in code
- **Decision:** an explicit mapping in `KNOWN_FILENAME_FIXES`, instead of renaming the file.
- **Why:** anyone who downloads the original dataset can reproduce the results without a
  manual step.
- **Status:** Active

### D6 — Normalization computed on the training set only
- **Decision:** `compute_normalization_stats()` receives only the training split; validation
  and test use the same statistics.
- **Why:** statistics computed on the whole dataset carry information from the test set.
- **Status:** Active

### D7 — Order in the `Dataset`: augmentation before normalization
- **Decision:** load (grayscale + resize) → tensor in [0, 1] → augmentation → normalization →
  1 → 3 channels.
- **Why:** photometric augmentations (brightness, contrast, gamma) assume pixels in [0, 1].
  After normalization there are negative values, and `ColorJitter` clips to [0, 1].
- **Status:** Active (commit `1f0dfb3`)

## Verification
- `uv run python src/data_loader.py`: 5,327 rows with an image; splits without leakage.
- Asserts in `make_splits()`: no sample and no `region_id` in two splits.
- Assert in `add_region_id()`: `region_id` is unique within each photo.
- `uv run pytest`: the same guarantees as automated tests (`tests/test_splits.py`).

## Open items
- The `SteelMicrostructureDataset` docstring still says the `transform` runs on the
  normalized tensor. Update it to reflect D7.
- Grouped cross-validation (`StratifiedGroupKFold`) for the classical baseline (block 04).
