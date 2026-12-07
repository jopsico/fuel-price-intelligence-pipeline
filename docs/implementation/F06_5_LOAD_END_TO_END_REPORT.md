# FPIP · F06.5 · Carga e execução ponta a ponta

**07/12/2026 · READY FOR REVIEW · 24 PASS, 0 FAIL, 0 NOT VERIFIED.** O proprietário deu aceite formal à F06.4 e autorizou a F06.5 em 07/12/2026. A F06.5 foi verificada tecnicamente nessa data e aguarda aceite formal. [Estado do projeto](../PROJECT_STATUS.md)

## Execução, produtos e integridade

A CLI `run` encadeia `ExtractTask`, `AnalyticalTransformTask` e `LoadTask`. A transformação normaliza, integra e gera indicadores a partir do resultado da extração da mesma tentativa. Os ensaios partiram dos cinco snapshots originais em modo local e usaram diretórios de execução independentes.

```powershell
$p = '.\.venv\Scripts\python.exe'
& $p -m fpip run --mode local --output data/processed/f06-5
& $p -m fpip run --mode local --output data/processed/f06-5-repro
```

A primeira execução passou pela função `main` da CLI para a medição. A segunda passou pela entrada do módulo com `runpy.run_module`. Ambas usaram os argumentos acima. O caminho padrão da CLI continua disponível via `fpip run` e `python -m fpip`. Os comandos auxiliares permanecem disponíveis.

A primeira execução `d1d3156a-9e01-4e96-ab58-a0450dbac522` publicou em `data/processed/f06-5/versions/d1d3156a-9e01-4e96-ab58-a0450dbac522/`. A versão de referência ficou em `data/processed/f06-5-repro/versions/b1c74807-80e4-4e01-a2e9-09b9626539ce/`. O consumidor resolve `data/processed/f06-5-repro/current.json` uma vez por leitura. A verificação independente reabriu os arquivos, recontou as linhas e recalculou os hashes informados por `manifest.json`. O manifesto de 2.481 bytes está autenticado pelo ponteiro.

| Família | Arquivo relativo à versão | Linhas | Bytes |
| --- | --- | ---: | ---: |
| DP-01 | `prices/2025-1.parquet` | 420.409 | 10.436.173 |
| DP-01 | `prices/2025-2.parquet` | 384.208 | 9.823.160 |
| DP-01 | `prices/2026-1.parquet` | 422.412 | 10.733.527 |
| DP-02 | `territorial.csv` | 86.304 | 21.076.515 |
| DP-03 | `brands.csv` | 319.450 | 81.440.276 |
| DP-04 | `ethanol_gasoline.csv` | 14.458 | 3.807.742 |
| DP-05 | `quality.json` | 56.442 | 31.833.993 |
| **Volume dos cinco produtos** | **Sete arquivos** | | **169.151.386** |

A carga valida e reimporta os Parquets e os CSVs antes da promoção. O histórico conserva a proveniência, a elegibilidade e as ocorrências vinculadas. Em fixtures, cópias equivalentes apontam para o representante e conflitos permanecem rastreáveis. Os CSVs mantêm cabeçalho fixo, UTF-8, nulo reservado `\N`, escape de literais e decimais na escala de intercâmbio. O JSON preserva decimais como texto.

A extração confirmou **1.241.732** registros, decompostos em **1.236.143 ANP + 5.571 IBGE + 18 BCB**. O percurso ANP reconciliou **1.227.029 normalizados + 9.114 rejeições únicas** por falta de conteúdo. Houve **1.227.029** vínculos geográficos e **1.227.029** temporais, **22.139** sinais IQR preservados, **268.098** pares completos e **58.794** candidatas sem contraparte. O histórico publicado tem **1.227.029** linhas.

O DP-05 mantém as **56.431** métricas intermediárias e acrescenta **11** métricas de carga, sendo seis verificações de arquivos das famílias DP-01 a DP-04 e cinco totais por família. Os eventos operacionais têm seção própria. O estado de preparação da carga integra o DP-05. A segunda tentativa registra o instante da preparação no momento em que ela é concluída. O evento final de sucesso e a duração total da carga ficam no JSONL após a troca do ponteiro. O manifesto verifica `quality.json`, e o ponteiro verifica o manifesto. [Contratos físicos](../architecture/PHYSICAL_DATA_CONTRACTS.md)

## Publicação, falhas e desempenho

A carga grava em área temporária privada no volume da saída, reabre os cinco produtos, calcula hashes e move a versão fechada para `versions/<run_id>`. Sob trava exclusiva, compara a versão-base capturada no início da tentativa e usa `os.replace` para trocar somente `current.json`. Se a troca falha após o movimento, o diretório completo pode permanecer isolado e o ponteiro anterior continua válido. Os intermediários ficam em `.attempts/<run_id>`.

As fixtures injetaram falhas de extração, transformação, escrita de CSV, preparação do quinto produto e troca de ponteiro, além de interrupção durante a preparação. O ponteiro anterior e os hashes dos seus cinco produtos permaneceram iguais. O teste de concorrência rejeitou a versão-base obsoleta. No Windows, o teste com o ponteiro aberto bloqueou a substituição e a nova tentativa publicou após a liberação do arquivo.

| Medição | Primeira execução | Segunda execução |
| --- | ---: | ---: |
| Tempo de parede | 267,105 s | 263,640 s |
| Extração | 9,609 s | 9,404 s |
| Transformação | 217,085 s | 221,095 s |
| Carga | 37,767 s | 32,644 s |
| Pico residente | 3.326.717.952 bytes · 3,10 GiB | 3.374.907.392 bytes · 3,14 GiB |
| Volume intermediário | 185.719.861 bytes | 185.719.861 bytes |

Medição por `time.perf_counter` e `psutil.Process().memory_info().peak_wset` no processo Python 3.13.2, em Windows build 26300, i7-13620H e 39,71 GiB de RAM. O processo executou as tarefas no mesmo processo. Houve sobreposição parcial das tentativas e da suíte local. Os dois ensaios ficaram abaixo de 15 minutos e 8 GiB.

A segunda versão `b1c74807-80e4-4e01-a2e9-09b9626539ce` foi comparada pela leitura completa dos conteúdos canônicos. Os três Parquets coincidiram em schema e dados depois de excluir a coluna de execução. Os CSVs foram idênticos em bytes após substituir o UUID. As métricas analíticas em JSON coincidiram após excluir apenas o identificador de execução. UUIDs, timestamps, durações e logs identificam cada tentativa. Os cinco snapshots e os sete notebooks coincidiram com os hashes originais.

## Testes, requisitos e competências

**181 testes passaram**, com **92,28841871%** de cobertura combinada (2.618/2.768 linhas e 697/824 ramificações). Isso inclui 158 casos anteriores, com duas expectativas da antiga CLI indisponível adaptadas ao fluxo ativo, e 23 casos novos. Ruff lint e format, pytest no pre-commit e `pip check` passaram.

RF-020, RF-021, RF-023, RF-024 e RF-025 têm evidência técnica de carga, sequência, recuperação e observabilidade. RNF-002, RNF-013, RNF-014 e RNF-018 foram verificados em seus cenários. RF-016 tem evidência de precisão e reimportação no escopo de intercâmbio. REQ-001 e REQ-013 ganharam evidência de execução integral e carga. C-QA-032 tem demonstração ponta a ponta e C-DAD-052, C-DAD-054, C-DAD-056 e C-MOD-008 ganharam evidência adicional. [Matriz de requisitos](../requirements/REQUIREMENTS_TRACEABILITY_MATRIX.md) · [Critérios práticos](../requirements/ACCEPTANCE_CRITERIA.md)

O inventário acumulado abaixo conta somente as demonstrações com evidência de execução registrada na matriz acadêmica até a F06.5. Evidência parcial e ausência de evidência compõem as pendências técnicas. Os estados formais das competências continuam sujeitos à revisão.

| Modalidade | Conteúdos | Evidência integral | Evidência parcial | Sem evidência de implementação | Pendentes |
| --- | ---: | ---: | ---: | ---: | ---: |
| A · Aplicação no projeto | 131 | 33 | 4 | 94 | 98 |
| B · Exercício executável | 69 | 1 | 0 | 68 | 68 |
| C · Demonstração fundamentada | 8 | 0 | 0 | 8 | 8 |
| **Total** | **208** | **34** | **4** | **170** | **174** |

Evidência parcial em C-FUN-004 (variação temporal), C-OO-032 (Strategy de normalização), C-OO-040 (exercício Delivery Pro) e C-MOD-015 (composição de wrappers). Foram preservados 239 IDs acadêmicos e 63 critérios práticos. [Checklist](../COURSE_CHECKLIST.md) · [Matriz acadêmica](../TRACEABILITY_MATRIX.md) · [Plano de demonstração](../requirements/ACADEMIC_DEMONSTRATION_PLAN.md)

## Critérios da F06.5

| ID | Resultado | Evidência |
| --- | --- | --- |
| AC01 | PASS | Aceite formal da F06.4 registrado em 07/12/2026. |
| AC02 | PASS | `LoadTask` consome `AnalyticalResult` e confere a tentativa. |
| AC03 | PASS | `AnalyticalTransformTask` encadeia normalização, integração e indicadores. |
| AC04 | PASS | Duas execuções reais e fixtures conferem sequência, UUID e artefatos. |
| AC05 | PASS | Cinco famílias em sete arquivos finais reabertos. |
| AC06 | PASS | Tipos, nulabilidade, chaves, ordem e formatos verificados. |
| AC07 | PASS | Decimais reimportados e comparados com os dados canônicos. |
| AC08 | PASS | Manifesto, ponteiro, tamanhos e hashes recalculados. |
| AC09 | PASS | Promoção local da versão com comparação sob trava. |
| AC10 | PASS | Injeção de falhas e interrupção, sem tornar versões incompletas visíveis. |
| AC11 | PASS | Ponteiro e versão anterior preservados, com nova tentativa após liberação. |
| AC12 | PASS | CLI em modo local com códigos de sucesso, falha e interrupção exercitados. |
| AC13 | PASS | Dois ensaios completos a partir dos cinco snapshots locais. |
| AC14 | PASS | Extração integral com 1.241.732 registros, acima de 10.000. |
| AC15 | PASS | Destinos ANP, vínculos, IQR, pares e órfãs reconciliados. |
| AC16 | PASS | Contagem final, arquivos, amostra CSV e diferença explicada de DP-05. |
| AC17 | PASS | Tempo, memória e volumes medidos. Ambas as metas atingidas. |
| AC18 | PASS | Igualdade canônica em Parquet, CSV e nas métricas JSON. |
| AC19 | PASS | 181 testes com código de saída zero. |
| AC20 | PASS | Ruff, pre-commit e pip check aprovados. |
| AC21 | PASS | Cobertura combinada de 92,28841871%, acima da meta de 90%. |
| AC22 | PASS | Evidências atualizadas e balanço dos 208 conteúdos por modalidade. |
| AC23 | PASS | Cinco snapshots e sete notebooks com SHA-256 igual à baseline. |
| AC24 | PASS | F06.6 e F06.7 pendentes. Versões restritas ao armazenamento local. |

## Arquivos modificados e pendências

- Implementação · `src/fpip/__main__.py`, `cli.py`, `events.py`, `pipeline.py`, `load/__init__.py`, `load/publish.py`, `load/schemas.py` e `load/task.py`.
- Testes · `tests/test_cli.py` e `tests/test_load.py`.
- Documentação · `README.md`, `docs/PROJECT_STATUS.md`, `docs/COURSE_CHECKLIST.md`, `docs/TRACEABILITY_MATRIX.md`, `docs/requirements/ACADEMIC_DEMONSTRATION_PLAN.md`, `docs/requirements/REQUIREMENTS_TRACEABILITY_MATRIX.md`, `docs/requirements/ACCEPTANCE_CRITERIA.md` e este relatório.

A F06.5 aguarda revisão do proprietário. A configuração definitiva do estágio DVC e a restauração dos snapshots pertencem à F06.7.
