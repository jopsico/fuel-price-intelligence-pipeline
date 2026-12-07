# FPIP · F06.3 · Integração geográfica e econômica

**06 de dezembro de 2026 · READY FOR REVIEW · 21 PASS, 0 FAIL, 0 NOT VERIFIED nos critérios desta fase.** O proprietário aprovou a F06.2 e autorizou a F06.3 em 06/12/2026. A verificação técnica da F06.3 ocorreu nessa data. O aceite formal da F06.3 está pendente. [Estado do projeto](../PROJECT_STATUS.md)

## Implementação e contratos

- `TransformTask` encadeia a extração tipada, `NormalizeTask` e `IntegrateTask`. A CLI `integrate` reabre a normalização CD-005/CD-009 e os envelopes IBGE e BCB da F06.1, verifica hashes, esquema e linhagem e produz `IntegrationResult`. O teste de composição torna os insumos brutos da fixture indisponíveis depois da extração e percorre as três etapas.
- `Geography` constrói CD-006 com IDs territoriais textuais, código municipal, UF, região, data e ramo. A busca por município e UF aplica igualdade literal, NFC, `casefold`, colapso de espaços e remoção de diacríticos. Colisões e conflitos bloqueiam atribuição automática. Os estados distinguem vínculo único, chave incompleta, município ausente, ambiguidade e conflito de referência.
- `aliases.json` contém a revisão DEC028-2026-12-05, a consulta documental de 04/12/2026 e o par literal `SANTANA DO LIVRAMENTO` + `RS` → `Sant'Ana do Livramento`, código `4317103`. A atribuição depende de destino cadastral único. Um código divergente ou candidato concorrente gera ambiguidade.
- `Inflation` materializa CD-007 para a série nacional SGS 433 e diagnostica lacunas, duplicidades, taxas inválidas e competências inválidas ou fora da janela. `real_price` multiplica o nominal pelo fator interno da cadeia para gerar o preço canônico. Junções à esquerda preservam observações com referências indisponíveis e os motivos por finalidade.
- O histórico intermediário usa o esquema `CD-008-interim/v1` e conserva uma linha por origem CD-005. Traz representante, grupo de origens, disposição e chave de negócio para os próximos incrementos. A publicação do CD-008 segue o grão aprovado por representante. [Regras de negócio](../requirements/BUSINESS_RULES.md) · [Contratos físicos](../architecture/PHYSICAL_DATA_CONTRACTS.md)

## Regressão real

| Medida | Observado |
| --- | ---: |
| Origens CD-005 e histórico intermediário | 1.227.029 em cada |
| Localidades resolvidas IBGE | 5.571, em 27 UFs e cinco regiões |
| Hierarquia IBGE | Dois ramos concordantes em 5.570 localidades. Ramo alternativo para Boa Esperança do Norte/MT (`5101837`). |
| Chaves município–UF | 419 observadas, 418 resolvidas antes do alias e 419 depois |
| Vínculos únicos antes do alias | 1.224.409 |
| Vínculos recuperados pelo alias | 2.620 |
| Vínculos únicos após o alias | 1.227.029 |
| Ausências geográficas, ambiguidades e conflitos após o alias | 0 em cada |
| Ceará | 35.154 observações em 11 municípios |
| Nordeste | 238.103 observações em 91 municípios |
| Competências mensais e vínculos temporais únicos | 18 e 1.227.029 |
| Preços reais persistidos | 1.227.029 |
| Identificadores perdidos, adicionados ou repetidos pelas junções | 0 em cada |

O cadastro IBGE é de 04/12/2026. A vigência territorial histórica do cadastro e do alias permanece **NOT VERIFIED**. O IPCA é nacional e mede a variação geral de preços. A correção utiliza a mesma série em todos os recortes e tem alcance nacional. [Métricas de descoberta](../../reports/discovery/integration_metrics.json)

A verificação independente releu os Parquets em lotes de 50.000 com PyArrow e comparou cada coluna de origem, a chave de negócio, os diagnósticos, as cinco elegibilidades herdadas e o nominal. Os identificadores `(snapshot, membro, ordinal)` coincidiram linha a linha e ocorreram exatamente uma vez. Os selos SHA-256 ordenados coincidiram antes e depois em cada semestre. O CD-009 anterior conserva as 9.114 rejeições por falta de conteúdo.

## Fatores e precisão

Para cada competência `t`, o fator-base de junho de 2026 é o produto cronológico de `1 + IPCA_k/100` em `t < k ≤ T`. O produto vazio vale 1. A taxa mensal mantém o sinal. O cálculo usa `Decimal` de 34 dígitos com `ROUND_HALF_UP`. O fator é persistido com 15 casas e o preço real com oito, usando o fator interno de 34 dígitos. O nominal e a taxa mensal mantêm a escala da fonte, duas casas nesta execução. Os campos monetários permanecem decimais em todas as etapas. A regressão comparou os 18 fatores com frações exatas e com a referência exploratória quantizada a 15 casas. Também verificou os 1.227.029 preços reais com frações exatas, considerando 7.985 combinações distintas de competência e nominal. Para o trecho julho–setembro de 2025, o nominal 100 resulta em 100,36947200 com as taxas −0,11% e +0,48%. Na base, o nominal 100 resulta em 100,00000000. [Referência exploratória](../../reports/discovery/ipca_factors_exploratory.json)

| Competência | IPCA mensal (%) | Fator persistido |
| --- | ---: | ---: |
| 2025-01 | 0,16 | 1,076001908816778 |
| 2025-02 | 1,31 | 1,062088548827143 |
| 2025-03 | 0,56 | 1,056173974569553 |
| 2025-04 | 0,43 | 1,051651871522009 |
| 2025-05 | 0,26 | 1,048924667386803 |
| 2025-06 | 0,24 | 1,046413275525542 |
| 2025-07 | 0,26 | 1,043699656418853 |
| 2025-08 | −0,11 | 1,044848990308192 |
| 2025-09 | 0,48 | 1,039857673475509 |
| 2025-10 | 0,09 | 1,038922643096722 |
| 2025-11 | 0,18 | 1,037055942400401 |
| 2025-12 | 0,33 | 1,033644914183596 |
| 2026-01 | 0,33 | 1,030245105335987 |
| 2026-02 | 0,70 | 1,023083520691149 |
| 2026-03 | 0,88 | 1,014158922176000 |
| 2026-04 | 0,67 | 1,007409280000000 |
| 2026-05 | 0,58 | 1,001600000000000 |
| 2026-06 | 0,16 | 1,000000000000000 |

## Artefatos e execução

A execução `0b9dc68b-6f73-4575-be17-16453f095f33` gravou seis arquivos em `data/interim/integration-0b9dc68b-6f73-4575-be17-16453f095f33/`. O manifesto `integration.json` identifica as execuções de normalização e extração, reconcilia estados, cobertura e identidades e registra os hashes dos cinco Parquets. A escrita usa diretório temporário e promoção após validação. Dados derivados e eventos reais permanecem locais sob as exclusões do Git.

| Arquivo | Linhas | Vínculos por alias | Bytes |
| --- | ---: | ---: | ---: |
| `geography.parquet` | 5.571 | — | 191.647 |
| `ipca.parquet` | 18 | — | 5.062 |
| `integrated-2025-1.parquet` | 420.409 | 817 | 24.285.962 |
| `integrated-2025-2.parquet` | 384.208 | 973 | 24.017.598 |
| `integrated-2026-1.parquet` | 422.412 | 830 | 24.733.212 |
| `integration.json` | — | — | 4.006 |
| **Total armazenado** | | | **73.237.487 bytes · 69,84 MiB** |

A tarefa `transform` registrou **65,707 s** no evento de sucesso, e a chamada CLI medida com `perf_counter` levou **66,021 s**. O pico residente do processo Windows (`peak_wset`) foi **1.530.781.696 bytes** (1.459,87 MiB). O armazenamento acima soma os tamanhos lógicos dos seis arquivos promovidos. A primeira tentativa real parou porque o Parquet reabriu a lista CD-009 com outro nome interno para o elemento. Após o ajuste, a validação verifica tipos e nulabilidade lógicos, além dos metadados do contrato. A tentativa interrompida ficou registrada no log local e nenhum diretório final correspondente foi promovido.

```powershell
$p = '.\.venv\Scripts\python.exe'
& $p -m fpip integrate --normalization data/interim/normalization-29e9e49b-fbe6-4552-9088-cd3898f24f0a
& $p -m ruff check src tests
& $p -m ruff format --check src tests
& $p -m pytest --cov=fpip --cov-branch --cov-report= --cov-report=json:.bootstrap/f063-contract-coverage.json
& $p -m pip check
$env:PRE_COMMIT_HOME = Join-Path (Get-Location).Path '.bootstrap\pre-commit'
$files = @(rg --files src tests -g '*.py')
& $p -m pre_commit run --files @files
```

**139 testes aprovados**, 114 anteriores e 25 novos, com fixtures públicas sintéticas. Ruff lint e format, `pip check` e os três hooks locais de pre-commit passaram. Cobertura combinada de **92,05269868%**, com 1.725 de 1.829 linhas e 441 de 524 ramificações exercitadas.

## Rastreabilidade

| Competências | Evidência nesta fase |
| --- | --- |
| C-FUN-008 | `Geography._resolve` consulta dicionários por par município–UF com testes de presença, ausência e colisão. |
| C-DAD-029 | `inflation._rate` converte taxa textual em `Decimal` e testa taxa ausente e inválida. |
| C-DAD-030, C-DAD-063 | `geography._variants` recompõe espaços e normaliza caixa e acentos. A suíte verifica as cinco etapas de busca. |
| C-QA-030, C-QA-034, C-QA-035 | Os testes parametrizados de geografia exercitam acentos, texto em branco, homônimos, colisões e o método esperado por caso. |
| C-QA-031 | O teste de composição percorre os artefatos tipados até o Parquet integrado. |
| REQ-012 | Evidência parcial de transformação a partir da extração até o histórico intermediário. |

RF-010, RF-011, RF-014 e RF-015 foram verificados no escopo da fase. RF-016 tem evidência parcial para precisão canônica e persistência. A precisão de apresentação e o ciclo de exportação e reimportação dos agregados aguardam fases posteriores. RF-005 e RF-023 ganharam evidência parcial de identidade, proveniência e composição. TA-010, TA-011, TA-014, TA-015, TA-054 e TA-055 têm evidência de execução, TA-005 ganhou evidência adicional e TA-016 e TA-060 têm evidência parcial. Os 208 conteúdos, 239 IDs da matriz acadêmica e 63 critérios práticos foram preservados. [Checklist acadêmica](../COURSE_CHECKLIST.md) · [Matriz acadêmica](../TRACEABILITY_MATRIX.md) · [Plano de demonstração](../requirements/ACADEMIC_DEMONSTRATION_PLAN.md) · [Matriz de requisitos](../requirements/REQUIREMENTS_TRACEABILITY_MATRIX.md) · [Critérios práticos](../requirements/ACCEPTANCE_CRITERIA.md)

## Critérios da F06.3

| ID | Resultado | Evidência |
| --- | --- | --- |
| AC01 | PASS | Aceite formal da F06.2 registrado em 06/12/2026. |
| AC02 | PASS | A execução real reabriu CD-005, CD-009 e as referências extraídas. A identificação da cadeia e os hashes constam nos manifestos. |
| AC03 | PASS | CD-006 reaberto com 5.571 códigos únicos e data cadastral. |
| AC04 | PASS | Testes cobrem literal, NFC, caixa, espaços, acentos, homônimos por UF e colisões. |
| AC05 | PASS | Teste de ramos divergentes e fallback real de Boa Esperança do Norte. |
| AC06 | PASS | Revisão DEC028 aplicada somente ao par literal do RS. O teste cobre concorrência e código divergente. |
| AC07 | PASS | Junção geográfica N:1 com 1.227.029 vínculos únicos e uma linha por origem. |
| AC08 | PASS | Fixtures distinguem falhas de correspondência e preservam elegibilidade independente da geografia. |
| AC09 | PASS | CD-007 contém 18 competências válidas. Fixtures cobrem lacunas, taxas inválidas e duplicidades. |
| AC10 | PASS | Junção temporal N:1 real. Fixtures verificam mudança de mês, data inválida e referência indisponível. |
| AC11 | PASS | Todos os 18 fatores conferidos com cálculo racional e referência exploratória, incluindo deflação e a base. |
| AC12 | PASS | Testes de empate e uso do fator interno. Preços reais da execução reconciliados a oito casas. |
| AC13 | PASS | Identidade, ordem, multiplicidade, valores e proveniência comparados após reabertura. |
| AC14 | PASS | CD-006, CD-007 e histórico intermediário com tipos, versão, hashes e contagens verificados. |
| AC15 | PASS | A fixture composta usa os artefatos após retirar os brutos e a CLI reabre a cadeia persistida. |
| AC16 | PASS | Contagens por território, alias, competência e partição conferidas com a descoberta. |
| AC17 | PASS | 139 testes aprovados, incluindo os 114 anteriores. |
| AC18 | PASS | Ruff, pre-commit e pip check aprovados. |
| AC19 | PASS | Cobertura combinada e medições de tempo, memória e armazenamento registradas. |
| AC20 | PASS | Matrizes, checklist, plano acadêmico e critérios atualizados com evidência por ID. |
| AC21 | PASS | Cinco snapshots e sete notebooks com SHA-256 idêntico à baseline. F06.4 permanece PENDING. |

## Arquivos e pendências

- Código e configuração · `src/fpip/cli.py`, `src/fpip/transform/aliases.json`, `geography.py`, `inflation.py`, `integration.py`, `result.py` e `pyproject.toml`.
- Testes · `tests/test_geography.py`, `tests/test_inflation.py` e `tests/test_integration.py`.
- Documentação · `docs/PROJECT_STATUS.md`, `docs/COURSE_CHECKLIST.md`, `docs/TRACEABILITY_MATRIX.md`, `docs/requirements/ACADEMIC_DEMONSTRATION_PLAN.md`, `docs/requirements/REQUIREMENTS_TRACEABILITY_MATRIX.md`, `docs/requirements/ACCEPTANCE_CRITERIA.md` e este relatório.

A F06.3 está disponível para revisão do proprietário. A F06.4 aguarda autorização para consumir o histórico intermediário. O pareamento, os indicadores e a publicação dos cinco produtos permanecem nas fases previstas.
