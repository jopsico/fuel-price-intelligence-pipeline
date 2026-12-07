# F06.2 · Validação e normalização

**06/12/2026 · READY FOR REVIEW · 20 PASS, 0 FAIL, 0 NOT VERIFIED.** O proprietário aprovou formalmente a F06.1 e autorizou a F06.2. A F06.3 aguarda aceite e autorização. [Status](../PROJECT_STATUS.md)

## Execução e reconciliação

~~~powershell
& .\.venv\Scripts\python.exe -m fpip normalize --extraction data/interim/extraction-713b0eb8-b3af-406a-b397-f3fcc404836f
~~~

`NormalizeTask` consome o `ExtractionResult` da F06.1. O contrato reaberto valida hashes antes e depois, metadados, ordem dos ordinais, estrutura e envelopes. A etapa reparte os registros por semestre da data de coleta e reúne todas as origens da partição antes de decidir unicidade e IQR. A mesma data civil sempre leva a chave de negócio ao mesmo semestre. Uma mesma tupla literal também fica na mesma partição, inclusive quando a data é inválida. `sem-data` preserva essas observações quando existem. Os 5.571 registros do IBGE e os 18 do BCB foram verificados como referências intermediárias para F06.3. A etapa lê apenas a saída anterior.

| Partição da coleta | Normalizados | Chaves completas distintas | IQR |
|---|---:|---:|---:|
| 2025.1 | 420.409 | 420.409 | 7.140 |
| 2025.2 | 384.208 | 384.208 | 7.404 |
| 2026.1 | 422.412 | 422.412 | 7.595 |
| **Total** | **1.227.029** | **1.227.029** | **22.139** |

O total da extração foi **1.241.732** (1.236.143 registros estruturais ANP + 5.571 IBGE + 18 BCB). A ANP reconciliou **1.227.029 normalizados + 9.114 sem conteúdo**, com zero registros de largura inválida. Houve **0 CNPJs com formato ou DV inválido, 0 CEPs com formato inválido**, zero chaves incompletas entre registros com conteúdo e zero duplicatas, repetições ou conflitos nesse mesmo universo. Estado cadastral de CNPJ permanece indisponível. São **seis produtos**, com **26.677 GNV em BRL/m³** e **1.200.352 observações em BRL/L**. As 22.139 vendas sinalizadas continuaram disponíveis.

| Finalidade | Estado observado nas 1.227.029 observações normalizadas |
|---|---|
| Histórico, estabelecimento, preço nominal nacional por mês e bandeira | 1.227.029 elegíveis em cada finalidade. |
| Geografia, competência econômica e correção | 1.227.029 com pré-condições locais atendidas em cada finalidade. Vínculos e cálculo pendentes. |
| Pareamento | 594.990 potenciais contribuintes de etanol ou gasolina comum, pendentes de contraparte. 632.039 fora da finalidade pelo produto. |

Compra está ausente nas **1.236.143** linhas estruturais e permanece consultável por origem no CD-004. Foram 957.236 ausências de complemento e 11.366 de bairro, incluindo os vazios. DQ-ANP-20251-23/02 vincula o bloco sem conteúdo a RB-001/RB-004. Os itens DQ-ANP terminados em -01, -05, -10 e -11 estão ligados respectivamente às contagens de compra, IQR e campos opcionais no manifesto. DQ-ANP-20252-24/25 remetem às unidades e à representação dos identificadores. [Inventário DQ](../discovery/DATA_QUALITY_INVENTORY.md) · [Critérios práticos](../requirements/ACCEPTANCE_CRITERIA.md)

## Intermediários e medição

A tentativa `29e9e49b-fbe6-4552-9088-cd3898f24f0a` contém três `observations-*.parquet` (**CD-005**), `rejected.parquet` (**CD-009**) e `normalization.json`, sob `data/interim/normalization-<run_id>/`. O CD-005 preserva o identificador da extração em `execucao`. O manifesto vincula as duas execuções e as referências. Rejeições registram o identificador da normalização. Venda nominal usa **decimal128(34,2)** nesta versão, com a escala individual preservada pelo texto de origem. Empates de cópias equivalentes seguem DEC040. Uma divergência descritiva conserva os atributos e suas origens, com uma contribuição por medida comum nos grãos independentes do atributo disputado. Preço conflitante fica isolado.

**75,85 s** na etapa e **76,26 s** da entrada do módulo à conclusão da CLI. O pico de memória residente foi **1,26 GiB** (1.358.270.464 bytes, peak_wset no mesmo processo Windows). Artefatos finais da etapa **58.501.529 bytes (55,79 MiB)**, excluindo as partições temporárias removidas na conclusão e os artefatos da F06.1. Um verificador independente reabriu os arquivos, conferiu schema, hashes, chaves únicas, ordinais, unidades, escala decimal, estados de identificação e IQR. Os dados privados permanecem nas áreas ignoradas pelo Git.

## Testes e rastreabilidade

**114 testes passaram**, incluindo os 66 anteriores. `ruff check`, `ruff format --check`, os três hooks do pre-commit e `pip check` passaram. `pytest --cov=fpip --cov-report=term-missing` e a exportação JSON registraram **91,8355%** combinados, com **1.251/1.328 linhas** e **290/350 ramificações**. Módulos abaixo de 90%: `__main__.py` (0% sob o coletor, exercitado em subprocesso), `cli.py` (88,24%), `extract/manifest.py` (79,78%), `extract/readers.py` (86,18%), `extract/result.py` (84,21%), `extract/transport.py` (88,28%) e `transform/partition.py` (87,86%).

RF-005, RF-008, RF-009, RF-012 e RF-013 têm prova no escopo da F06.2. RF-006, RF-007, RF-016, RF-020, RNF-002 e REQ-012 têm evidências parciais em relação ao ETL integral. Competências com demonstração neste incremento: C-FUN-005, C-DAD-014, C-DAD-029, C-DAD-030, C-DAD-063 e C-QA-035. Os 208 conteúdos, os 239 IDs acadêmicos e os 63 critérios práticos foram preservados. [Matriz de requisitos](../requirements/REQUIREMENTS_TRACEABILITY_MATRIX.md) · [Matriz acadêmica](../TRACEABILITY_MATRIX.md)

| Critério | Estado | Evidência |
|---|---|---|
| AC01 | PASS | Aceite da F06.1 pelo proprietário em 06/12/2026. F06.2 autorizada. |
| AC02 | PASS | NormalizeTask recebe ExtractionResult. Os testes retiraram as fontes sintéticas originais e a etapa passou com os intermediários. |
| AC03 | PASS | Testes unitários distinguem preço, estabelecimento, geografia, tempo, bandeira e pareamento. Vínculos externos conservam estado pendente. |
| AC04 | PASS | 9.114 linhas sem conteúdo e zero falhas de largura reais. Rejeição individual por origem e contagem separada de incidências. |
| AC05 | PASS | Formatos ASCII e DV de CNPJ e formato de CEP testados, incluindo zeros iniciais. Nenhum inválido entre as linhas reais com conteúdo. |
| AC06 | PASS | Datas civis, competência, partição real e preço positivo. Datas inválidas ficam em sem-data nas fixtures. |
| AC07 | PASS | Seis produtos distintos. Duas grafias de metro cúbico convergem para BRL/m³. Combinações incompatíveis diagnosticadas. |
| AC08 | PASS | Nominal em decimal128(34,2) no recorte. Ida e volta da escala, rejeição de overflow e escala fora do contrato. |
| AC09 | PASS | Origem técnica, revisão da extração e valores brutos rastreáveis. Conferência independente por hash e ordinal. |
| AC10 | PASS | Fixtures cobrem cópia literal, repetição normalizada, conflito de preço e divergência de bandeira. O preço conflitante fica sem representante. |
| AC11 | PASS | 1.227.029 chaves completas distintas, verificação após reunir lotes e arquivos pelo semestre da data real. |
| AC12 | PASS | RB-001 a RB-006, RB-009 e RB-010 aplicadas no recorte pertinente. 22.139 sinais de IQR preservados. |
| AC13 | PASS | Três Parquets CD-005, rejeitados CD-009 e manifesto. Parquets, contagens e hashes reabertos e confirmados. |
| AC14 | PASS | Teste encadeia a execução real de ExtractTask e NormalizeTask sobre fixtures. CLI reabre o mesmo contrato. |
| AC15 | PASS | Reconciliação real com a F06.1 e a descoberta por semestre, produto, unidade e IQR. |
| AC16 | PASS | 114 testes passaram, incluindo os 66 anteriores. |
| AC17 | PASS | Ruff lint, Ruff format, três hooks pre-commit e pip check concluídos com sucesso. |
| AC18 | PASS | 91,8355% combinados. Etapa 75,85 s, 1,26 GiB de pico e 55,79 MiB persistidos. |
| AC19 | PASS | Evidência incluída nas matrizes e nos TA afetados. Os conjuntos de identificadores foram preservados. |
| AC20 | PASS | Cinco snapshots e sete notebooks com hashes confirmados. F06.3 PENDING. |

Criados `extract/result.py`, os subpacotes `transform` e `quality`, dois arquivos de testes e este relatório. Alterados `cli.py`, `config.py`, status, checklist, matrizes e anotações de evidência nos critérios práticos. A infraestrutura e os intermediários estão prontos para a revisão. Resolução geográfica, uso do SGS, cálculo monetário e produtos analíticos pertencem a fases posteriores.
