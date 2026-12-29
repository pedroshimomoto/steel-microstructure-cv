# Steel Microstructure Classification (Bainite × Martensite)

A Computer Vision project applied to Materials Science: classify steel micrographs as
**Bainite** or **Martensite**, and measure whether the model learns the *phase* or just the
*microscope* that captured the image (*domain shift*).

> **Status:** in development. Data loader done; EDA in progress.
> See the [roadmap](#roadmap) and the [documented decisions](docs/README.md) (in Portuguese;
> translation in progress).

## Central question

The micrographs come from the **same 20 steel samples**, imaged by **3 microscopes** under
several settings (aperture, exposure, filter, objective). Color and contrast change a lot
between instruments, regardless of the phase. So:

1. Does a classifier trained on one microscope work on another?
2. Which preprocessing steps (grayscale, per-image normalization, CLAHE, augmentation)
   reduce this dependence on the instrument?

## Dataset

- **Source:** *A Systematically Designed Open-Access Dataset for Cross-Microscope Machine
  Learning Benchmarking in Complex Steel Microstructure Classification*, Zenodo,
  DOI [10.5281/zenodo.19851246](https://doi.org/10.5281/zenodo.19851246) (CC-BY 4.0)
- **5,327 patches** from **20 steel samples** (`SampleIDHarm`, A–T)
- **3 microscopes** (0, 1, 2) × **3 magnifications** (20x, 50x, 100x)
- **Classes:** Bainite (2,477) and Martensite (2,850)

Within a microscope, the same physical region appears in up to 4 acquisition settings. The
dataset therefore has **1,967 unique physical regions**, not 5,327 independent examples.
Details in [docs/01-dados-e-data-loader.md](docs/01-dados-e-data-loader.md).

## Key methodological decisions

| Decision | Why |
|---|---|
| Split grouped by **physical sample** (`SampleIDHarm`), not by patch or by `ID` | Patches from the same sample are correlated; splitting by patch leaks information and inflates accuracy |
| Region key (`region_id`) with an anti-leakage assert | The same area appears in several settings; it must never be in two splits |
| Train / validation / test, with the test set evaluated **only once** | Validation guides the decisions; the test set measures the final result without bias |
| Normalization statistics computed **on the training set only** | Avoids leaking information from the test set |
| **Cross-microscope** test with the same samples as the regular test | Isolates the effect of changing the instrument |
| Ablation with one variable at a time and fixed splits | Lets each gain be attributed to a specific change |

## Structure

```
steel-microstructure-cv/
├── README.md
├── pyproject.toml / uv.lock     ← dependencies (uv)
├── docs/                        ← decisions and plans for each block
├── data/                        ← not in Git
│   ├── raw/                     ← Zenodo dataset extracted here
│   └── processed/
├── notebooks/
│   └── 01_eda.ipynb             ← exploratory data analysis
├── reports/figures/             ← figures saved by the notebooks
├── runs/                        ← experiment records (config, splits, metrics)
├── src/
│   ├── data_loader.py           ← metadata, splits, PyTorch Dataset
│   ├── experiment.py            ← seeding and experiment tracking
│   └── viz.py                   ← figure helpers
├── tests/                       ← split leakage tests (pytest)
└── models/                      ← checkpoints (not in Git)
```

## How to reproduce

Requires [uv](https://docs.astral.sh/uv/) and Python 3.14.

1. Install the dependencies:
   ```bash
   uv sync
   ```
2. Download the dataset from [Zenodo](https://doi.org/10.5281/zenodo.19851246) and extract it
   into `data/raw/`, so that these exist:
   ```
   data/raw/Dataset_Patches_Microscope_Metadata.xlsx
   data/raw/Dataset/<Sample>_<Phase>_<n>/<file>.png
   ```
3. Run the data loader self-check and the tests:
   ```bash
   uv run python src/data_loader.py
   uv run pytest
   ```
4. Open the notebooks:
   ```bash
   uv run jupyter lab
   ```

## Roadmap

Full plan, with the phase order and the division of work: [docs/00-plano.md](docs/00-plano.md).

- [x] Data loader: metadata, grouped splits, `region_id`, PyTorch Dataset
- [x] Infrastructure: experiment tracking in `runs/`, split tests, seeds
- [ ] EDA (`01_eda.ipynb`), including the input-resolution decision
- [ ] Classical baseline: Random Forest on texture features + intensity-only baseline
- [ ] CNN (ResNet18, transfer learning): grayscale baseline + global normalization
- [ ] Ablation: augmentation, per-image normalization, CLAHE
- [ ] Final evaluation: per setting, consistency across versions, cross-microscope, Grad-CAM

## Results

*To be filled in at the end of the ablation.*

| Experiment | Val | Test | Test cross | Consistency |
|---|---|---|---|---|
| Random Forest (texture) | | | | |
| CNN baseline (gray + global norm.) | | | | |
| + augmentation | | | | |
| + per-image normalization | | | | |
| + CLAHE | | | | |

## License and citation

The dataset is distributed under CC-BY 4.0. Cite the original work when using the data
(DOI 10.5281/zenodo.19851246).
