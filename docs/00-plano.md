# 00 — Plano do projeto

**Status:** 🚧 Em andamento
**Arquivos:** todos (visão geral)
**Última atualização:** 2026-12-13

## Contexto
Os blocos 01–03 definem os dados, o protocolo de ablação e a EDA. Este documento organiza
**a ordem de execução** de todos os blocos e registra **como dividir o trabalho entre
código escrito à mão e código gerado com IA**. Cada fase tem um documento próprio, que
detalha as decisões.

## Fases

| Fase | Bloco | Entrega | Status |
|---|---|---|---|
| 0 | Infraestrutura | Registro de experimentos em `runs/`, testes `pytest` dos splits, `reports/figures/`, seeds | ✅ |
| 1 | [03 — EDA](03-eda.md) | Notebook completo, figuras do README, decisão de resolução | 🚧 |
| 2 | 04 — Baseline clássico | Textura (LBP/GLCM) + RF/LogReg, CV agrupada, baseline só de intensidade | 📋 |
| 3 | 05 — CNN baseline | `src/train.py` por config, ResNet18, CV agrupada | 📋 |
| 4 | 06 — Ablação | Tabela de ablação seguindo o [protocolo do bloco 02](02-condicoes-de-aquisicao.md) | 📋 |
| 5 | 07 — Avaliação final | Teste único, `test_cross`, consistência, Grad-CAM, intervalos de confiança | 📋 |
| 6 | Fechamento | README com resultados e figuras; texto curto opcional | 📋 |

### Fase 0 — Infraestrutura mínima
Feita antes dos experimentos, porque é o que torna o protocolo "uma variável por vez"
(bloco 02, D2) verificável na prática.

- **Registro de experimentos:** cada execução grava em `runs/<data>_<nome>/` um JSON com a
  config completa (pré-processamento, modelo, seed, amostras de cada split) e as métricas.
  Um script agrega os JSONs na tabela de resultados do README.
- **Testes (`pytest`):** transformar em testes as garantias anti-vazamento de
  `make_splits()` e `make_cross_microscope_splits()` (nenhuma amostra nem `region_id` em
  dois splits; `test_cross` com as mesmas amostras do `test`).
- **Seeds:** uma função única (`random`, `numpy`, `torch`) chamada por todo script.
- Criar `reports/figures/` (pendência do bloco 03).

### Fase 1 — EDA
Seguir o roteiro do [bloco 03](03-eda.md) e incluir dois pontos que afetam decisões:

- **Resolução:** todo patch de 20x tem 96×96 px; 50x e 100x têm 256×256
  (`pd.crosstab([df.MicroscopeID, df.Magnification], df.ImageSizePx)`). O padrão
  `image_size=224` amplia os patches de 20x em ~2,3×, sem ganho de informação e com custo
  alto em CPU. Decidir o tamanho de entrada (96 nativo ou 128) e registrar no bloco 03.
- **Amostras com uma única fase:** 14 das 20 amostras têm só uma fase; apenas A, B, M, N,
  O e T têm as duas (`df.groupby('SampleIDHarm').Phase.value_counts()`). Risco de atalho:
  o modelo pode aprender a reconhecer a amostra (polimento, ataque) em vez da fase. O split
  agrupado mede isso honestamente; a fase 2 testa diretamente.

### Fase 2 — Baseline clássico
- Features de textura (LBP, GLCM) com Random Forest e regressão logística.
- **Validação cruzada agrupada** por `SampleIDHarm` (`StratifiedGroupKFold`, 5 folds).
  Métrica: acurácia balanceada e F1-macro, como média ± desvio entre folds.
- **Baseline só de intensidade** (média e desvio por patch): se ele tiver desempenho alto,
  há atalhos de brilho/contraste nos dados, o que é evidência direta para a pergunta
  central.
- Nunca usar condições de aquisição como feature (bloco 02, D3).

### Fase 3 — CNN baseline
- `src/train.py` controlado por config: ResNet18 pré-treinada, primeiro só a cabeça e
  depois fine-tuning completo; early stopping pela acurácia balanceada na validação.
- Treino em CPU (sem GPU NVIDIA na máquina de desenvolvimento). Com entrada de 96–128 px e
  ~750 patches de treino, uma época deve levar da ordem de 1 minuto *(estimativa, a medir)*.
- **CV agrupada também na CNN:** a validação fixa tem só 2 amostras (C, M; ver bloco 01,
  D3), pouco para decidir a ablação. Se o custo em CPU permitir, as comparações usam a
  média dos folds.

### Fase 4 — Ablação
Executar exatamente o plano em etapas do [bloco 02](02-condicoes-de-aquisicao.md). Cada
linha da tabela corresponde a uma config registrada na fase 0.

### Fase 5 — Avaliação final
Além do já previsto no bloco 02 (teste uma única vez, desempenho por configuração,
consistência por `region_id`, `test` × `test_cross`):

- **Grad-CAM** em exemplos de `test` e `test_cross`: evidência visual de onde o modelo olha.
- **Intervalo de confiança por bootstrap sobre as amostras**: com 3 amostras no teste, um
  valor pontual sem incerteza é enganoso.

### Fase 6 — Fechamento
Preencher a tabela de resultados e as figuras do README. Opcional: um texto curto (post
ou PDF) contando a história do domain shift.

## Decisões

### D1 — Divisão do trabalho entre código à mão e IA
- **Decisão:** dividir por camada.
  - **À mão:** as decisões (escrever a entrada "D" no bloco *antes* de pedir o código); o
    loop de treino da CNN, ao menos uma vez (forward, loss, backward, `model.eval()`,
    `torch.no_grad()`); a interpretação dos resultados e as conclusões.
  - **Com IA:** código repetitivo (gráficos, salvar figuras, configs, agregação de
    resultados, testes), migração de notebook para `src/`, extração de features.
  - **IA como revisora:** procurar vazamento de dados e criticar decisões antes da
    implementação.
- **Regra:** todo diff precisa poder ser explicado linha a linha; se não der, reescrever.
- **Por quê:** o valor do projeto está no método (splits, protocolo, avaliação), que é
  trabalho de arquitetura. Escrever o loop de treino uma vez é o que torna visíveis os bugs
  clássicos de ML.
- **Alternativas descartadas:**
  - *Tudo à mão:* lento demais no código repetitivo, sem ganho de aprendizado.
  - *Tudo com IA:* perde-se a capacidade de defender as escolhas e de reconhecer bugs
    metodológicos.
- **Status:** Ativa

## Verificação
- Cada fase concluída tem o documento do bloco com status ✅ e o roadmap do README marcado.
- Todo número na tabela de resultados aponta para um diretório em `runs/`.

## Pendências
- Criar os documentos 04–07 a partir do [template](_template.md) quando cada fase começar.
