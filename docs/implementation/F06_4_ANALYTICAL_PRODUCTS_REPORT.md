# FPIP · F06.4 · Produtos analíticos

**06/12/2026 · READY FOR REVIEW · 20 PASS, 0 FAIL, 0 NOT VERIFIED nos critérios da fase.** O proprietário aceitou a F06.3 e autorizou a F06.4 em 06/12/2026. A verificação técnica da F06.4 ocorreu na mesma data. O aceite da F06.4 está pendente. [Estado do projeto](../PROJECT_STATUS.md)

## Produtos e grãos

A CLI `analyze` reabre o histórico CD-008 intermediário da F06.3, as duas referências e os manifestos e rejeições anteriores. `AnalyticsTask` verifica os hashes, as identidades, as referências e as contagens antes de promover os intermediários. `AnalyticalTransformTask` encadeia a extração tipada, a transformação integrada e os produtos da fase. O resultado `AnalyticalResult` leva a referência ao DP-01 e os artefatos necessários à futura carga.

| Produto | Grão e conteúdo | Linhas | Baixo suporte |
| --- | --- | ---: | ---: |
| DP-01 | Origem técnica no histórico integrado. Três semestres, com os grupos de origem, estados e diagnósticos da F06.3. | 1.227.029 | — |
| DP-02 | Mês × território × produto × unidade × medida × ponderação. 72.784 linhas municipais, 10.928 de UF, 2.160 regionais e 432 nacionais. | 86.304 | 9.900 |
| DP-03 | Mês × território × produto × unidade × medida × bandeira literal. 261.090 linhas municipais, 36.748 de UF, 13.550 regionais e 8.062 nacionais. | 319.450 | 204.146 |
| DP-04 | Mês × território × estimando. 7.526 linhas posto–dia por recorte, 720 de baixo suporte, e 6.932 município–mês, 712 de baixo suporte. | 14.458 | 1.432 |
| DP-05 | Métrica por fonte, tarefa, recorte e uso ou regra. Inclui cobertura, vínculos, elegibilidade, incidências, IQR e reconciliação de origens. | 56.431 | — |

| Combustível | Origens DP-01 | Linhas DP-02 | Linhas DP-03 |
| --- | ---: | ---: | ---: |
| Diesel | 131.783 | 15.346 | 50.142 |
| Diesel S10 | 221.657 | 16.218 | 62.628 |
| Etanol | 271.644 | 16.116 | 62.648 |
| Gasolina comum | 323.346 | 16.240 | 68.564 |
| Gasolina aditivada | 251.922 | 16.204 | 62.802 |
| GNV | 26.677 | 6.180 | 12.666 |

DP-02 e DP-03 usam o nominal e o real canônico de junho/2026, separados por produto e unidade. A média por observação divide pelo número de contribuintes. A equiponderação divide a soma das médias municipais pelo número de municípios contribuintes, nos recortes UF, região e Brasil. Os municípios integram simultaneamente os níveis aplicáveis. Ceará, Nordeste e Brasil são recortes sobrepostos. As distribuições usam o grupo mensal inteiro, quantis tipo 7 e desvio padrão populacional. DP-03 conserva a grafia literal e reconcilia a cobertura de bandeira com o universo de cada medida. As contagens descrevem a amostra pesquisada.

As agregações usam os preços persistidos, aritmética decimal de 34 dígitos, `ROUND_HALF_UP` e frequências integrais para os momentos. Valores monetários são gravados a oito casas e razões a 15. O denominador zero produz medida nula. O baixo suporte sinaliza grupos com menos de 10 observações ou pares, ou menos de três estabelecimentos válidos do universo correspondente. Os limites são operacionais. [Regras](../requirements/BUSINESS_RULES.md) · [Catálogo](../requirements/DATA_PRODUCTS_CATALOG.md)

## Regressão e verificação independente

Foram recontados 1.227.029 registros, 419 municípios, 18 competências, seis produtos e 22.139 sinais IQR preservados. Os recortes contêm 35.154 observações em 11 municípios do Ceará e 238.103 em 91 municípios do Nordeste. No Brasil, foram observados 9.741 estabelecimentos válidos e 410 dias distintos. O DP-05 reconciliou 1.236.143 entradas ANP com 1.227.029 origens integradas e 9.114 rejeições exclusivas por falta de conteúdo. A extração de todas as fontes totalizou 1.241.732 registros. Os 22.139 sinais coincidiram no nível nacional e na soma por UF e competência. O valor de compra esteve ausente nas 1.236.143 entradas.

A releitura independente dos Parquets da F06.3 usou aritmética racional e distribuições ordenadas. As **54 comparações** de ponderação para gasolina comum em BRL/L coincidiram com a descoberta, com os mesmos universos e denominadores. A maior diferença absoluta no Ceará foi **R$ 0,11993597/L**, em fevereiro/2025. [Oráculos da descoberta](../../reports/discovery/integration_metrics.json)

| Gasolina comum em BRL/L, Ceará, fevereiro/2025 | Base | Média | Mediana | Q1 / Q3 | Desvio populacional |
| --- | --- | ---: | ---: | ---: | ---: |
| Nominal por observação | 464 observações | 6,40752155 | 6,49000000 | 5,99000000 / 6,69000000 | 0,34779059 |
| Nominal com peso igual por município | 10 municípios | 6,52745752 | — | — | — |
| Real por observação | 464 observações | 6,80535527 | 6,89295468 | 6,36191041 / 7,10537239 | 0,36938441 |
| Nominal de uma bandeira observada | 129 observações | 6,54682171 | 6,69000000 | 6,49000000 / 6,77000000 | 0,29682032 |

### Etanol e gasolina comum

O estimando posto–dia divide cada venda nominal de etanol pela venda nominal de gasolina comum em BRL/L no mesmo estabelecimento e dia, e tira a média das razões. O estimando município–mês divide as duas médias nominais marginais, incluindo preços elegíveis com ou sem contraparte posto–dia.

| Reconciliação nacional | Observado |
| --- | ---: |
| Observações candidatas | 594.990 |
| Pares completos e observações usadas | 268.098 pares, 536.196 observações |
| Órfãs de gasolina comum | 55.248 |
| Órfãs de etanol | 3.546 |
| Candidatas ambíguas ou impedidas | 0 |
| Municípios-mês com os dois produtos | 6.872 |
| Municípios-mês só com gasolina comum | 60, com razão nula |

Em fevereiro/2025, a verificação independente reproduziu a razão média **0,802442330708361** em **401 pares** de 144 estabelecimentos do Ceará, com dez órfãs de etanol e 63 de gasolina no recorte. Em Fortaleza, reproduziu **0,806858247838869** pela razão das médias **4,91267045** e **6,08864130**, com **176** etanóis e **184** gasolinas. O mesmo município-mês teve **173** pares completos, contabilizados como suporte adicional. A eficiência dos veículos está fora do universo das fontes.

## Artefatos e qualidade

A tentativa `7b2ad503-b7d3-491b-8b7f-8e31c00e4b11` gravou em `data/interim/analytics-7b2ad503-b7d3-491b-8b7f-8e31c00e4b11/`. São quatro Parquets privados e o manifesto `analytics.json`, que registra esquemas, hashes, contagens, partições e a referência ao DP-01. A releitura conferiu chaves únicas e ordem dos indicadores, os hashes e todas as flags de baixo suporte. Os cinco snapshots e os sete notebooks mantiveram os hashes da descoberta.

| Arquivo | Bytes |
| --- | ---: |
| `territorial.parquet` | 2.872.428 |
| `brands.parquet` | 7.837.687 |
| `ethanol_gasoline.parquet` | 697.956 |
| `quality.parquet` | 456.922 |
| `analytics.json` | 4.388 |
| **Novos intermediários** | **11.869.381 bytes · 11,32 MiB** |

A duração da tarefa no log foi **76,762 s**. A CLI medida com `perf_counter` levou **77,097 s**, com pico residente Windows de **1.070.362.624 bytes** (1.020,78 MiB). O total em disco soma os tamanhos lógicos dos cinco novos arquivos. O histórico DP-01 permanece referenciado no diretório da F06.3.

```powershell
$p = '.\.venv\Scripts\python.exe'
& $p -m fpip analyze --integration data/interim/integration-0b9dc68b-6f73-4575-be17-16453f095f33
& $p -m ruff check src tests
& $p -m ruff format --check src tests
& $p -m pytest --cov=fpip --cov-branch --cov-report=term --cov-report=json:.bootstrap/f064-coverage.json
& $p -m pip check
$env:PRE_COMMIT_HOME = Join-Path (Get-Location).Path '.bootstrap\pre-commit'
$files = @(rg --files src tests -g '*.py')
& $p -m pre_commit run --files @files
```

**158 testes aprovados**, 139 anteriores e 19 novos, com fixtures independentes de rede e dados privados. Ruff lint e format, `pip check` e os três hooks locais passaram. A cobertura combinada de produção foi **92,89481849%**, com 2.362 de 2.487 linhas e 632 de 736 ramificações exercitadas.

## Rastreabilidade

Demonstração integral no escopo técnico de C-DAD-028 (`PriceGroup.summary`), C-OO-020 (expressões geradoras de momentos), C-QA-031 (composição com releitura) e C-QA-035 (fronteiras de suporte parametrizadas). C-FUN-004 tem evidência parcial de operações sobre preços, com a variação temporal explícita pendente. C-OO-021 e C-DAD-043 continuam pendentes para os exercícios de normalização de coleção e de visualização, respectivamente. REQ-012 tem evidência de transformação da extração às cinco famílias intermediárias. REQ-013, carga, permanece pendente.

RF-017, RF-018, RF-019 e RF-030 têm evidência técnica nesta fase. RF-020 foi verificado no escopo intermediário. RF-016, RF-023 e RNF-002 receberam evidência parcial dos resultados persistidos e da composição. Os 208 conteúdos, os 239 IDs da matriz e os 63 critérios práticos foram preservados. [Checklist](../COURSE_CHECKLIST.md) · [Matriz acadêmica](../TRACEABILITY_MATRIX.md) · [Plano de demonstração](../requirements/ACADEMIC_DEMONSTRATION_PLAN.md) · [Matriz de requisitos](../requirements/REQUIREMENTS_TRACEABILITY_MATRIX.md) · [Critérios práticos](../requirements/ACCEPTANCE_CRITERIA.md)

## Critérios da F06.4

| ID | Resultado | Evidência |
| --- | --- | --- |
| AC01 | PASS | Aceite da F06.3 registrado em 06/12/2026. |
| AC02 | PASS | CLI e composição consomem CD-008, dimensões, manifestos e rejeições. Teste executado após retirada dos brutos sintéticos. |
| AC03 | PASS | CD-010 com medidas nominais e reais nos quatro níveis territoriais. |
| AC04 | PASS | Duas ponderações com denominadores explícitos. As 54 comparações coincidiram com a descoberta. |
| AC05 | PASS | Caso sintético em lotes de tamanho um e releitura independente de distribuições reais. |
| AC06 | PASS | CD-011 preserva rótulos e reconcilia as contribuições elegíveis de bandeira. |
| AC07 | PASS | Estimando posto–dia com 268.098 pares e testes de data, multiplicidade e denominador. |
| AC08 | PASS | Estimando município–mês com 6.872 razões e denominadores marginais. |
| AC09 | PASS | 594.990 candidatas = 2 × 268.098 pares + 55.248 órfãs de gasolina + 3.546 de etanol. |
| AC10 | PASS | Cobertura, diagnósticos, disposições e rejeições em DP-05, incluindo IQR por UF e competência. |
| AC11 | PASS | Testes de 9/10, 2/3 e 0/0. Todas as flags reais recontadas e os grupos preservados. |
| AC12 | PASS | Contexto decimal, quantis, desvio populacional, escalas e empates verificados. |
| AC13 | PASS | Contratos Parquet e manifesto reabertos com schema, ordenação, contagens e hashes verificados. |
| AC14 | PASS | Regressão real concluída sobre as três partições da F06.3. |
| AC15 | PASS | Recomputação independente de preços, bandeira, ponderações e ambos os estimandos. |
| AC16 | PASS | 158 testes aprovados, incluindo os 139 anteriores. |
| AC17 | PASS | Ruff, pre-commit e pip check aprovados. |
| AC18 | PASS | Meta de cobertura combinada atingida. Tempo, pico residente e bytes registrados. |
| AC19 | PASS | Evidência vinculada a requisitos, competências e critérios afetados. |
| AC20 | PASS | Cinco snapshots e sete notebooks idênticos à baseline. F06.5 permanece PENDING. |

## Arquivos e pendências

- Código · `src/fpip/cli.py`, `src/fpip/quality/iqr.py`, `src/fpip/transform/analytics.py`, `indicators.py`, `pairs.py` e `reconcile.py`.
- Testes · `tests/test_analytics.py` e `tests/test_indicators.py`.
- Documentação · `docs/PROJECT_STATUS.md`, `docs/COURSE_CHECKLIST.md`, `docs/TRACEABILITY_MATRIX.md`, `docs/requirements/ACADEMIC_DEMONSTRATION_PLAN.md`, `docs/requirements/REQUIREMENTS_TRACEABILITY_MATRIX.md`, `docs/requirements/ACCEPTANCE_CRITERIA.md` e este relatório.

A F06.4 aguarda aceite do proprietário. A carga, a publicação definitiva dos cinco produtos e a consolidação final de eventos pertencem à F06.5, que aguarda autorização. A vigência territorial histórica continua **NOT VERIFIED**.
