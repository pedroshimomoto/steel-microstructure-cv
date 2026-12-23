# Classificação de Microestrutura de Aço (Bainita × Martensita)

Projeto de Computer Vision aplicado a Ciência dos Materiais: classificar micrografias de aço
entre **Bainita** e **Martensita**, e medir se o modelo aprende a *fase* ou apenas o
*microscópio* que capturou a imagem (*domain shift*).

> **Status:** em desenvolvimento. Data loader pronto; EDA em andamento.
> Veja o [roadmap](#roadmap) e as [decisões documentadas](docs/README.md).

## Pergunta central

As micrografias foram capturadas da **mesma região** por **3 microscópios** e em várias
configurações (abertura, exposição, filtro, objetiva). A cor e o contraste mudam muito entre
equipamentos, sem relação com a fase. Então:

1. Um classificador treinado em um microscópio funciona em outro?
2. Quais pré-processamentos (grayscale, normalização por imagem, CLAHE, augmentation)
   reduzem essa dependência do equipamento?

## Dataset

- **Fonte:** *A Systematically Designed Open-Access Dataset for Cross-Microscope Machine
  Learning Benchmarking in Complex Steel Microstructure Classification*, Zenodo,
  DOI [10.5281/zenodo.19851246](https://doi.org/10.5281/zenodo.19851246) (CC-BY 4.0)
- **5.327 patches** de **20 amostras** de aço (`SampleIDHarm`, A–T)
- **3 microscópios** (0, 1, 2) × **3 magnificações** (20x, 50x, 100x)
- **Classes:** Bainita (2.477) e Martensita (2.850)

A mesma região física aparece em até 4 configurações de aquisição. Por isso o dataset tem
**1.967 regiões físicas únicas**, não 5.327 exemplos independentes. Detalhes em
[docs/01-dados-e-data-loader.md](docs/01-dados-e-data-loader.md).

## Decisões metodológicas principais

| Decisão | Por quê |
|---|---|
| Split agrupado por **amostra física** (`SampleIDHarm`), não por patch nem por `ID` | Patches da mesma amostra são correlacionados; separar por patch vaza informação e infla a acurácia |
| Chave de região (`region_id`) com assert anti-vazamento | A mesma área aparece em várias configurações; nunca pode estar em dois splits |
| Treino / validação / teste, com teste avaliado **uma única vez** | Validação guia as decisões; o teste mede o resultado final sem viés |
| Normalização calculada **só no treino** | Evita vazamento de informação do teste |
| Teste **cross-microscope** com as mesmas amostras do teste normal | Isola o efeito de trocar o equipamento |
| Ablação com uma variável por vez e splits fixos | Permite atribuir cada ganho a uma mudança específica |

## Estrutura

```
steel-microstructure-cv/
├── README.md
├── pyproject.toml / uv.lock     ← dependências (uv)
├── docs/                        ← decisões e planos de cada bloco
├── data/                        ← fora do Git
│   ├── raw/                     ← dataset do Zenodo extraído aqui
│   └── processed/
├── notebooks/
│   └── 01_eda.ipynb             ← análise exploratória
├── src/
│   └── data_loader.py           ← metadados, splits, Dataset PyTorch
└── models/                      ← checkpoints (fora do Git)
```

## Como reproduzir

Requer [uv](https://docs.astral.sh/uv/) e Python 3.14.

1. Instale as dependências:
   ```bash
   uv sync
   ```
2. Baixe o dataset do [Zenodo](https://doi.org/10.5281/zenodo.19851246) e extraia em
   `data/raw/`, de forma que existam:
   ```
   data/raw/Dataset_Patches_Microscope_Metadata.xlsx
   data/raw/Dataset/<Amostra>_<Fase>_<n>/<arquivo>.png
   ```
3. Rode o self-check do data loader:
   ```bash
   uv run python src/data_loader.py
   ```
4. Abra os notebooks:
   ```bash
   uv run jupyter lab
   ```

## Roadmap

Plano completo, com a ordem das fases e a divisão de trabalho: [docs/00-plano.md](docs/00-plano.md).

- [x] Data loader: metadados, splits agrupados, `region_id`, Dataset PyTorch
- [x] Infraestrutura: registro de experimentos em `runs/`, testes dos splits, seeds
- [ ] EDA (`01_eda.ipynb`), incluindo decisão da resolução de entrada
- [ ] Baseline clássico: Random Forest com features de textura + baseline só de intensidade
- [ ] CNN (ResNet18, transfer learning): baseline grayscale + normalização global
- [ ] Ablação: augmentation, normalização por imagem, CLAHE
- [ ] Avaliação final: por configuração, consistência entre versões, cross-microscope, Grad-CAM

## Resultados

*A preencher ao final da ablação.*

| Experimento | Val | Test | Test cross | Consistência |
|---|---|---|---|---|
| Random Forest (textura) | | | | |
| CNN baseline (gray + norm. global) | | | | |
| + augmentation | | | | |
| + normalização por imagem | | | | |
| + CLAHE | | | | |

## Licença e citação

O dataset é distribuído sob CC-BY 4.0. Cite o trabalho original ao usar os dados
(DOI 10.5281/zenodo.19851246).
