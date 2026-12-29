# 02 — Acquisition conditions and ablation protocol

**Status:** 📋 Planned
**Files:** `src/preprocessing.py` (to be created), `src/data_loader.py`
**Last updated:** 2026-12-29

## Context
`ExposureHarm`, `ApertureHarm`, `ObjectivHarm` and `FilterHarm` change how the image looks
without changing the phase. The model has to learn the microstructure and ignore these
variations, and the project has to **prove** it with a reproducible protocol.

| Condition | What changes in the image |
|---|---|
| `ExposureHarm` | global brightness (camera exposure time) |
| `ApertureHarm` | contrast × resolution (aperture diaphragm) |
| `ObjectivHarm` | `standard` (bright field) or `DIC` (relief enhancement) |
| `FilterHarm` | color / light temperature (`DLF` or no filter) |

The values are "harmonized" (`Harm`): relative categories standardized across microscopes,
not exact physical measurements. *(Inferred from the naming pattern; to be confirmed in the
paper.)*

## Decisions

### D1 — Train on all settings of one microscope + magnification
- **Decision:** the baseline uses microscope 0, 20x, with its 4 settings (2 apertures ×
  2 filters).
- **Why:** more data and more robustness; the setting variation works as natural
  augmentation. Since the settings are not correlated with the phase, there is no shortcut
  for the model.
- **Discarded alternative:** filter a single setting (~280 patches). Kept as an extra
  experiment.
- **Status:** Active

### D2 — Protocol: one variable at a time
- **Decision:** same splits (`seed=42`), same architecture, same epochs and same metric in
  every experiment. Comparisons always on **validation**; the test set is evaluated once, at
  the end.
- **Why:** it is the only way to attribute each gain to a specific change.
- **Status:** Active

### D3 — Never use the acquisition conditions as features
- **Decision:** these columns never go into the model (not even the Random Forest).
- **Why:** they are instrument metadata, not information about the material.
- **Status:** Active

## Step-by-step plan

1. **Split by specimen + `region_id`:** done (see [01](01-data-and-data-loader.md), D1–D2).
2. **Baseline:** grayscale + global normalization from the training set, no augmentation.
3. **+ Moderate augmentation** (training only): flips, 90° rotations,
   brightness/contrast/gamma. Kept only if it improves validation.
4. **Preprocessing, tested separately** on top of the best previous configuration:
   - 4a. per-image normalization (mean 0 / std 1 per patch), for exposure differences
   - 4b. CLAHE (local contrast), for aperture differences
   - 4c. both combined, only if both help
5. **Final evaluation** (test set, once):
   - accuracy per `ApertureHarm` and `FilterHarm`
   - consistency: % of `region_id`s with the same prediction across all settings
   - `test` vs `test_cross` (train on microscope 0, test on microscope 2)
6. **Document the ablation** with a single table in the README.

## Verification
- Identical splits across experiments (compare the sample lists from `describe_split`).
- Normalization statistics recomputed on the training set for each preprocessing variant.

## Open items
- `ObjectivHarm = DIC` cannot be removed by preprocessing; it depends on augmentation and on
  the per-setting evaluation.
- The microscopes share **no** acquisition setting (EDA, block 03). Train-on-0 / test-on-2
  therefore changes the instrument and the settings at the same time; the per-setting
  evaluation cannot separate the two across microscopes.
