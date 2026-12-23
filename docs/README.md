# Documentação de decisões

Cada bloco do projeto tem um documento com **o que foi decidido, por quê e quais alternativas
foram descartadas**. O objetivo é que qualquer pessoa (inclusive você daqui a 3 meses) entenda
o raciocínio sem precisar reler o código ou o histórico de conversas.

## Índice

| # | Bloco | Status |
|---|---|---|
| 00 | [Plano do projeto](00-plano.md) | 🚧 Em andamento |
| 01 | [Dados e data loader](01-dados-e-data-loader.md) | ✅ Concluído |
| 02 | [Condições de aquisição e protocolo de ablação](02-condicoes-de-aquisicao.md) | 📋 Planejado |
| 03 | [Análise exploratória (EDA)](03-eda.md) | 🚧 Em andamento |

Próximos blocos previstos: `04-baseline-random-forest.md`, `05-cnn-baseline.md`,
`06-ablacao.md`, `07-avaliacao-final.md`.

## Convenções

- Um arquivo por bloco, numerado na ordem de desenvolvimento: `NN-nome-do-bloco.md`.
- Comece copiando o [template](_template.md).
- **Decisões não são apagadas.** Se uma decisão mudar, marque a antiga como
  *Substituída* e registre a nova com a data e o motivo. O histórico do raciocínio também
  tem valor.
- Números citados (contagens, métricas) devem dizer de onde vieram: script, notebook ou
  célula.
