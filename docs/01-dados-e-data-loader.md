# 01 — Dados e data loader

**Status:** ✅ Concluído
**Arquivos:** `src/data_loader.py`
**Última atualização:** 2026-12-13

## Contexto
Antes de qualquer modelo, é preciso carregar os metadados, ligar cada linha da planilha à
sua imagem e dividir os dados em treino, validação e teste **sem vazamento de informação**.

## Achados nos dados
Fonte: inspeção da planilha `Dataset_Patches_Microscope_Metadata.xlsx` e self-check
`uv run python src/data_loader.py`.

- **Hierarquia:** amostra física (`SampleIDHarm`, 20) → ROI (`roi_id`) → foto (`ID`, 474) →
  patch (5.327).
- **`ID` não é a amostra.** Cada `ID` é uma foto com um único microscópio, magnificação e
  configuração (abertura, exposição, filtro, objetiva, ataque químico).
- **Cada amostra aparece nos 3 microscópios.** Isso viabiliza o teste cross-microscope.
- **Fotos da mesma ROI têm IDs consecutivos**, um por configuração (ex.: 228–231).
- **Regiões físicas:** 1.967 no total. 1.112 têm 4 versões, 12 têm 3 (amostra S, microscópio
  2, 50x, com uma configuração faltando) e 843 têm 1 (microscópio 1, que tem uma configuração
  por magnificação).
- **Configurações não estão correlacionadas com a fase:** ~47% Bainita / 53% Martensita em
  todas.
- **Um arquivo com nome divergente:** `D_Bainite_1/228_C_Bainite_01.png`, que a planilha lista
  como `228_D_Bainite_01`.

## Decisões

### D1 — Agrupar os splits por `SampleIDHarm`
- **Decisão:** nenhuma amostra física aparece em mais de um split.
- **Por quê:** patches da mesma amostra compartilham composição, tratamento térmico, polimento
  e ataque. Se a mesma amostra estiver em treino e teste, o modelo pode acertar por
  "reconhecer a amostra", sem aprender a fase.
- **Alternativas descartadas:**
  - *Split por patch:* vazamento direto, porque o mesmo patch em outra configuração cairia no
    teste.
  - *Split por `ID`* (proposta inicial): a mesma região física, fotografada em outra
    configuração ou microscópio, cairia em treino e teste.
- **Status:** Ativa

### D2 — Chave de região física (`region_id`)
- **Decisão:** `region_id = roi_id + Phase + PatchID`, onde `roi_id` é uma sequência de IDs
  consecutivos dentro de (amostra, microscópio, magnificação, `EtchingID`).
- **Por quê:** é necessária para (a) garantir por assert que nenhuma região cruza splits e
  (b) medir a consistência das predições entre configurações (bloco 07).
- **Evidência:** correlação de pixels (imagens em cinza, padronizadas):

  | Comparação | Correlação média |
  |---|---|
  | mesmo `PatchID`, configurações diferentes, mesmo bloco | **0,82** |
  | `PatchID`s diferentes | ~0 |
  | mesmo `PatchID`, blocos diferentes da mesma amostra | ~0,10 |

- **Detalhe:** o bloco inclui `EtchingID` porque, no microscópio 1 a 100x, IDs consecutivos
  (ex.: 74/75) têm ataques químicos diferentes e não são a mesma área.
- **Status:** Ativa

### D3 — Split estratificado e agrupado: 70 / 15 / 15
- **Decisão:** `StratifiedGroupKFold` aplicado duas vezes (primeiro separa o teste, depois a
  validação), `seed=42`. As frações são de **amostras**, não de patches.
- **Por quê:** mantém a proporção de fases o mais próxima possível sem quebrar os grupos.
- **Limitação:** com 20 amostras, a validação fica com 2 e o teste com 3. No baseline
  (microscópio 0, 20x), a validação tem 104 M / 36 B e o teste 72 M / 164 B. Por isso as
  métricas devem ser **acurácia balanceada / F1**, e o baseline clássico usará validação
  cruzada agrupada.
- **Status:** Ativa

### D4 — Teste cross-microscope com as mesmas amostras do teste normal
- **Decisão:** `make_cross_microscope_splits()` divide as amostras uma vez; o `test_cross`
  contém as **mesmas amostras de teste**, fotografadas por outro microscópio.
- **Por quê:** a diferença entre `test` e `test_cross` isola o efeito do equipamento. Com
  amostras diferentes, a diferença misturaria "amostra nova" e "microscópio novo".
- **Status:** Ativa

### D5 — Corrigir o nome divergente em código
- **Decisão:** mapeamento explícito em `KNOWN_FILENAME_FIXES`, em vez de renomear o arquivo.
- **Por quê:** quem baixar o dataset original consegue reproduzir sem passo manual.
- **Status:** Ativa

### D6 — Normalização calculada só no treino
- **Decisão:** `compute_normalization_stats()` recebe apenas o split de treino; validação e
  teste usam as mesmas estatísticas.
- **Por quê:** estatísticas calculadas com o dataset inteiro carregam informação do teste.
- **Status:** Ativa

### D7 — Ordem no `Dataset`: augmentation antes da normalização
- **Decisão:** carregar (grayscale + resize) → tensor [0, 1] → augmentation → normalização →
  1 → 3 canais.
- **Por quê:** augmentations fotométricas (brilho, contraste, gama) assumem pixels em [0, 1].
  Depois da normalização há valores negativos, e o `ColorJitter` corta para [0, 1].
- **Status:** Ativa (commit `1f0dfb3`)

## Verificação
- `uv run python src/data_loader.py`: 5.327 linhas com imagem; splits sem vazamento.
- Asserts em `make_splits()`: nenhuma amostra e nenhum `region_id` em dois splits.
- Assert em `add_region_id()`: `region_id` é único dentro de cada foto.

## Pendências
- A docstring de `SteelMicrostructureDataset` ainda diz que o `transform` roda no tensor
  normalizado. Atualizar para refletir a D7.
- Validação cruzada agrupada (`StratifiedGroupKFold`) para o baseline clássico (bloco 04).
