# Decision log

Each block of the project has a document with **what was decided, why, and which
alternatives were discarded**. The goal is that anyone (including you, three months from now)
can follow the reasoning without rereading the code or the conversation history.

## Index

| # | Block | Status |
|---|---|---|
| 00 | [Project plan](00-plan.md) | 🚧 In progress |
| 01 | [Data and data loader](01-data-and-data-loader.md) | ✅ Done |
| 02 | [Acquisition conditions and ablation protocol](02-acquisition-conditions.md) | 📋 Planned |
| 03 | [Exploratory data analysis (EDA)](03-eda.md) | 🚧 In progress |

Next planned blocks: `04-baseline-random-forest.md`, `05-cnn-baseline.md`,
`06-ablation.md`, `07-final-evaluation.md`.

## Conventions

- One file per block, numbered in development order: `NN-block-name.md`.
- Start by copying the [template](_template.md).
- **Decisions are never deleted.** If a decision changes, mark the old one as
  *Superseded* and record the new one with the date and the reason. The history of the
  reasoning has value too.
- Quoted numbers (counts, metrics) must say where they came from: script, notebook or cell.
