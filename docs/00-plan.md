# 00 — Project plan

**Status:** 🚧 In progress
**Files:** all (overview)
**Last updated:** 2026-12-30

## Context
Blocks 01–03 define the data, the ablation protocol and the EDA. This document sets **the
execution order** of all blocks and records **how to split the work between hand-written
code and AI-generated code**. Each phase has its own document with the detailed decisions.

## Phases

| Phase | Block | Deliverable | Status |
|---|---|---|---|
| 0 | Infrastructure | Experiment tracking in `runs/`, `pytest` split tests, `reports/figures/`, seeds | ✅ |
| 1 | [03 — EDA](03-eda.md) | Complete notebook, README figures, input-resolution decision | ✅ |
| 2 | 04 — Classical baseline | Texture (LBP/GLCM) + RF/LogReg, grouped CV, intensity-only baseline | 📋 |
| 3 | 05 — CNN baseline | Config-driven `src/train.py`, ResNet18, grouped CV | 📋 |
| 4 | 06 — Ablation | Ablation table following the [block 02 protocol](02-acquisition-conditions.md) | 📋 |
| 5 | 07 — Final evaluation | Single test run, `test_cross`, consistency, Grad-CAM, confidence intervals | 📋 |
| 6 | Wrap-up | README with results and figures; optional short write-up | 📋 |

### Phase 0 — Minimal infrastructure
Done before the experiments, because it is what makes the "one variable at a time" protocol
(block 02, D2) verifiable in practice.

- **Experiment tracking:** each run writes to `runs/<date>_<name>/` a JSON with the full
  config (preprocessing, model, seed, samples in each split) and the metrics. A script
  aggregates the JSONs into the README results table.
- **Tests (`pytest`):** turn the anti-leakage guarantees of `make_splits()` and
  `make_cross_microscope_splits()` into tests (no sample and no `region_id` in two splits;
  `test_cross` with the same samples as `test`).
- **Seeds:** a single function (`random`, `numpy`, `torch`) called by every script.
- Create `reports/figures/` (open item from block 03).

### Phase 1 — EDA
Follow the [block 03](03-eda.md) outline and include two points that affect decisions:

- **Resolution:** every 20x patch is 96×96 px; 50x and 100x are 256×256
  (`pd.crosstab([df.MicroscopeID, df.Magnification], df.ImageSizePx)`). The default
  `image_size=224` upscales the 20x patches by ~2.3×, with no information gain and a high CPU
  cost. Decide the input size (native 96 or 128) and record it in block 03.
- **Single-phase samples:** 14 of the 20 samples have only one phase; only A, B, M, N, O and
  T have both (`df.groupby('SampleIDHarm').Phase.value_counts()`). Shortcut risk: the model
  may learn to recognize the sample (polishing, etching) instead of the phase. The grouped
  split measures this honestly; phase 2 tests it directly.

### Phase 2 — Classical baseline
- Texture features (LBP, GLCM) with Random Forest and logistic regression.
- **Grouped cross-validation** by `SampleIDHarm` (`StratifiedGroupKFold`, 5 folds).
  Metrics: balanced accuracy and macro-F1, as mean ± standard deviation across folds.
- **Intensity-only baseline** (mean and standard deviation per patch): if it scores high,
  the data has brightness/contrast shortcuts, which is direct evidence for the central
  question.
- Never use acquisition conditions as features (block 02, D3).

### Phase 3 — CNN baseline
- Config-driven `src/train.py`: pretrained ResNet18, first only the head and then full
  fine-tuning; early stopping on validation balanced accuracy.
- Training on CPU (no NVIDIA GPU on the development machine). With 96–128 px inputs and
  ~750 training patches, one epoch should take on the order of 1 minute *(estimate, to be
  measured)*.
- **Grouped CV for the CNN too:** the fixed validation set has only 2 samples (C, M; see
  block 01, D3), too few to decide the ablation. If the CPU cost allows, comparisons use the
  mean across folds.

### Phase 4 — Ablation
Run exactly the step-by-step plan from [block 02](02-acquisition-conditions.md). Each row of
the table corresponds to a config recorded by the phase 0 tracking.

### Phase 5 — Final evaluation
Besides what block 02 already plans (single test run, performance per setting, consistency
per `region_id`, `test` × `test_cross`):

- **Grad-CAM** on `test` and `test_cross` examples: visual evidence of where the model looks.
- **Bootstrap confidence interval over samples:** with 3 samples in the test set, a point
  value without uncertainty is misleading.

### Phase 6 — Wrap-up
Fill in the README results table and figures. Optional: a short text (post or PDF) telling
the domain-shift story.

## Decisions

### D1 — Splitting the work between hand-written code and AI
- **Decision:** split by layer.
  - **By hand:** the decisions (write the "D" entry in the block *before* asking for the
    code); the CNN training loop, at least once (forward, loss, backward, `model.eval()`,
    `torch.no_grad()`); interpreting the results and drawing the conclusions.
  - **With AI:** repetitive code (plots, saving figures, configs, result aggregation,
    tests), moving notebook code into `src/`, feature extraction.
  - **AI as reviewer:** look for data leakage and challenge decisions before implementation.
- **Rule:** every diff must be explainable line by line; if it is not, rewrite it.
- **Why:** the value of the project is in the method (splits, protocol, evaluation), which is
  architecture work. Writing the training loop once is what makes the classic ML bugs visible.
- **Discarded alternatives:**
  - *Everything by hand:* too slow on repetitive code, with no learning gain.
  - *Everything with AI:* loses the ability to defend the choices and to spot methodological
    bugs.
- **Status:** Active

### D2 — Repository language: English
- **Decision:** everything in the repository (README, docs, notebooks, figures, code, commits)
  is written in English.
- **Why:** the project is a portfolio piece for international positions.
- **Status:** Active (2026-12-29)

## Verification
- Every finished phase has its block document with status ✅ and the README roadmap checked.
- Every number in the results table points to a directory in `runs/`.

## Open items
- Create documents 04–07 from the [template](_template.md) when each phase starts.
