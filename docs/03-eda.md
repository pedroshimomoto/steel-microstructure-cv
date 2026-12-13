# 03 — Análise exploratória (EDA)

**Status:** 🚧 Em andamento
**Arquivos:** `notebooks/01_eda.ipynb`
**Última atualização:** 2026-12-13

## Contexto
Conhecer os dados antes de modelar e produzir as figuras do README. A EDA também deve
confirmar visualmente os achados do bloco [01](01-dados-e-data-loader.md) e justificar as
decisões de pré-processamento do bloco [02](02-condicoes-de-aquisicao.md).

## Roteiro do notebook

| Seção | Pergunta a responder | Feito |
|---|---|---|
| 1. Setup e carregamento | Quais colunas o `build_dataframe()` adiciona? | ☐ |
| 2. Visão geral da planilha | Há tipos errados, nulos ou textos inconsistentes? | ☐ |
| 3. Distribuição das classes | O dataset é balanceado no geral e por amostra? | ☐ |
| 4. Microscópio × magnificação | Onde faltam dados? (heatmap) | ☐ |
| 5. Hierarquia amostra → ROI → foto → patch | Qual o tamanho efetivo do dataset? | ☐ |
| 6. Condições de aquisição × fase | Alguma configuração está ligada à fase? | ☐ |
| 7. Imagens: por fase, mesma região nas 4 configurações, mesma amostra nos 3 microscópios | Dá para diferenciar as fases a olho? O grayscale basta? | ☐ |
| 8. Estatísticas de intensidade | O brilho varia mais entre fases ou entre microscópios? | ☐ |
| 9. Conferir o split | A proporção de fases é parecida entre os splits? | ☐ |
| 10. Conclusões | — | ☐ |

## Decisões

### D1 — Heatmap anotado para microscópio × magnificação
- **Decisão:** `sns.heatmap(crosstab, annot=True, fmt="d")`.
- **Por quê:** duas variáveis categóricas com contagens; a cor destaca as combinações sem dados
  (100x só no microscópio 1) e o desequilíbrio, e `annot` mantém os números.
- **Alternativa descartada:** barras agrupadas. São melhores para comparar valores, mas os
  zeros ficam invisíveis.
- **Status:** Ativa

## Achados
*A preencher conforme o notebook avança.*

## Pendências
- Salvar as figuras finais em `reports/figures/` para o README.
