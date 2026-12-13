# 02 — Condições de aquisição e protocolo de ablação

**Status:** 📋 Planejado
**Arquivos:** `src/preprocessing.py` (a criar), `src/data_loader.py`
**Última atualização:** 2026-12-13

## Contexto
`ExposureHarm`, `ApertureHarm`, `ObjectivHarm` e `FilterHarm` mudam a aparência da imagem
sem mudar a fase. O modelo precisa aprender a microestrutura e ignorar essas variações, e o
projeto precisa **provar** isso com um protocolo reprodutível.

| Condição | O que muda na imagem |
|---|---|
| `ExposureHarm` | brilho global (tempo de exposição da câmera) |
| `ApertureHarm` | contraste × resolução (diafragma de abertura) |
| `ObjectivHarm` | `standard` (campo claro) ou `DIC` (realce de relevo) |
| `FilterHarm` | cor / temperatura da luz (`DLF` ou sem filtro) |

Os valores são "harmonizados" (`Harm`): categorias relativas padronizadas entre os
microscópios, não medidas físicas exatas. *(Inferência pelo padrão dos nomes; confirmar no
paper.)*

## Decisões

### D1 — Treinar com todas as configurações de um microscópio + magnificação
- **Decisão:** o baseline usa microscópio 0, 20x, com as 4 configurações (2 aberturas × 2
  filtros).
- **Por quê:** mais dados e mais robustez; a variação de configuração funciona como
  augmentation natural. Como as configurações não estão correlacionadas com a fase, não há
  atalho para o modelo.
- **Alternativa descartada:** filtrar uma única configuração (~280 patches). Fica como
  experimento extra.
- **Status:** Ativa

### D2 — Protocolo: uma variável por vez
- **Decisão:** mesmos splits (`seed=42`), mesma arquitetura, mesmas épocas e mesma métrica em
  todos os experimentos. Comparações sempre na **validação**; o teste é avaliado uma vez, no
  final.
- **Por quê:** é a única forma de atribuir cada ganho a uma mudança específica.
- **Status:** Ativa

### D3 — Nunca usar as condições de aquisição como feature
- **Decisão:** essas colunas não entram no modelo (nem no Random Forest).
- **Por quê:** são metadados do equipamento, não informação do material.
- **Status:** Ativa

## Plano em etapas

1. **Split por espécime + `region_id`:** feito (ver [01](01-dados-e-data-loader.md), D1–D2).
2. **Baseline:** grayscale + normalização global do treino, sem augmentation.
3. **+ Augmentation moderado** (só no treino): flips, rotações de 90°, brilho/contraste/gama.
   Mantém só se melhorar a validação.
4. **Pré-processamento, testado separadamente** sobre a melhor configuração anterior:
   - 4a. normalização por imagem (média 0 / desvio 1 por patch), para diferenças de exposição
   - 4b. CLAHE (contraste local), para diferenças de abertura
   - 4c. as duas combinadas, só se ambas ajudarem
5. **Avaliação final** (teste, uma vez):
   - acurácia por `ApertureHarm` e `FilterHarm`
   - consistência: % de `region_id` com a mesma predição em todas as configurações
   - `test` vs `test_cross` (treino no microscópio 0, teste no 2)
6. **Documentar a ablação** com uma tabela única no README.

## Verificação
- Splits idênticos entre experimentos (comparar as listas de amostras do `describe_split`).
- Estatísticas de normalização recalculadas no treino para cada variante de pré-processamento.

## Pendências
- `ObjectivHarm = DIC` não pode ser removido por pré-processamento; depende do augmentation e
  da avaliação por configuração.
