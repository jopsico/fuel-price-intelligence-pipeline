# F06.1 · Extração de dados

**06/12/2026 · READY FOR REVIEW · 20 PASS, 0 FAIL, 0 NOT VERIFIED.** A F06.0 recebeu aceite formal do proprietário. A extração operou com Python 3.13.2 e a .venv aprovada na F05. A [F06.2](../PROJECT_STATUS.md) aguarda aceite e autorização.

## Execução real

Comando operacional na raiz do projeto:

~~~powershell
& .\.venv\Scripts\python.exe -m fpip extract
~~~

`extract` usa o manifesto local como escopo e aceita `--root`, `--input`, `--manifest`, `--output` e a configuração da F06.0. Os caminhos do manifesto são relativos à raiz e devem resolver dentro de `--input`. A CLI restringe a extração a snapshots locais. `run` continua indisponível para o ETL integral. A estratégia HTTP foi exercitada apenas por mocks. `HttpTransport.acquire` é explícito e pode preservar uma revisão de hash e tamanho esperados. Usa timeout de conexão/leitura de 5/20 s, TLS, resposta 200 e até três tentativas somente para falhas transitórias selecionadas. Uma resposta 403 encerra a tentativa.

| Snapshot | Registros | Vazios | Grupos Parquet | Arquivo intermediário | Bytes |
|---|---:|---:|---:|---|---:|
| ca-2025-01.zip | 429.523 | 9.114 | 9 | 001-anp.parquet | 12.366.313 |
| ca-2025-02.zip | 384.208 | 0 | 8 | 002-anp.parquet | 12.194.600 |
| ca-2026-01.zip | 422.412 | 0 | 9 | 003-anp.parquet | 12.431.516 |
| municipalities.json | 5.571 | 0 | — | 004-ibge.json | 5.108.459 |
| ipca_2025-01_2026-06.json | 18 | 0 | — | 005-bcb.json | 7.402 |

**Total de 1.241.732 registros extraídos.** A ANP contribuiu com 1.236.143 registros estruturais, incluindo 9.114 completamente vazios. Mesmo usando apenas os **1.227.029 registros ANP com conteúdo**, o mínimo acadêmico de **10.000** foi superado. Zero registros malformados no recorte real. Testes sintéticos distinguem vazio de largura incorreta, conferem 9.999/10.000 e preservam origens com ordinais não contíguos quando há diagnóstico.

A execução `713b0eb8-b3af-406a-b397-f3fcc404836f` produziu **42.111.464 bytes (40,16 MiB)** sob `data/interim/extraction-<run_id>/`. Os três Parquets mantêm as 16 strings originais, o struct de origem e os metadados CD-004. IBGE e BCB usam envelopes JSON com registro aninhado, posição original e proveniência. O diretório também contém `extraction.json` e `diagnostics.jsonl`. O log operacional fica em `reports/execution/<run_id>.jsonl`. O resultado tipado inclui o diretório, seus artefatos e contagens para a futura transformação. Os artefatos reais permanecem locais e ignorados pelo Git.

Tempo de **8,52 s** na etapa e **8,91 s** da entrada do módulo ao retorno da CLI. Pico de memória residente de **265,41 MiB** (278.298.624 bytes, `psutil` peak_wset do mesmo processo Windows). A primeira tentativa de amostragem via CIM foi interrompida por permissão indisponível e não produziu medição. As medidas acima são da extração local. A verificação posterior releu schema, grupos, ordinais, envelopes e SHA-256 dos artefatos. Os cinco originais e os sete notebooks continuaram com hashes de referência.

## Testes, rastreabilidade e critérios

Executados `ruff check src tests`, `ruff format --check src tests`, `pytest --cov=fpip --cov-report=term-missing`, `pip check` e `pre_commit run --files` nos 20 arquivos Python. **66 testes passaram**, com **90% de cobertura combinada com ramificações**, 679 de 736 linhas executáveis medidas. As primeiras provas HTTP expuseram a restrição de hardlink no Windows isolado. A promoção passou a renomear um diretório fechado da mesma unidade, com verificação da cópia em caso de concorrência.

RF-002 e RF-004 foram comprovados na extração. REQ-010 e REQ-011 têm evidência operacional. RF-001 tem evidência local e HTTP simulada. RF-003 verifica contratos e ordinais de registros delimitáveis. Um erro fatal de parsing ou integridade encerra a tentativa e preserva a causa. RF-005 tem a identidade técnica e a linhagem comprovadas. A chave de negócio permanece para a normalização. RNF-005 tem evidência de seleção e substituição do transporte. [Matriz de requisitos](../requirements/REQUIREMENTS_TRACEABILITY_MATRIX.md) · [Matriz acadêmica](../TRACEABILITY_MATRIX.md)

| Critério | Estado | Evidência |
|---|---|---|
| AC01 | PASS | Aceite F06.0 e autorização F06.1 registrados em 06/12/2026. |
| AC02 | PASS | LocalTransport leu os cinco snapshots sem rede e a fixture pública. |
| AC03 | PASS | HttpTransport verificado por mocks, com TLS, limites de conexão/leitura, três tentativas no máximo e 403 sem repetição. |
| AC04 | PASS | make_transport seleciona LocalTransport ou HttpTransport pelo modo. |
| AC05 | PASS | SHA-256, tamanho, manifesto e CRC conferidos. Testes rejeitam cópias alteradas antes da conclusão. |
| AC06 | PASS | Três ZIPs lidos por parser CSV e reabertos em Parquet. |
| AC07 | PASS | 5.571 objetos IBGE materializados. Ramos geográficos preservados. |
| AC08 | PASS | 18 objetos SGS 433 materializados com datas e taxas textuais. |
| AC09 | PASS | Verificador independente confrontou ordinais, envelopes, hashes e contagens. |
| AC10 | PASS | 26 grupos Parquet observados. Fixture confirma salto no ordinal depois de um registro malformado. |
| AC11 | PASS | ExtractTask registrada via executor observado e devolve ExtractionResult com referências tipadas. |
| AC12 | PASS | Três Parquets, dois JSONs envelopados, manifesto de extração e diagnóstico privado. |
| AC13 | PASS | Log JSONL da extração real e testes de falha e sucesso com diagnóstico. |
| AC14 | PASS | 1.241.732 registros materializados. A ANP sozinha tem 1.227.029 registros com conteúdo. Fronteiras 9.999/10.000 testadas. |
| AC15 | PASS | Valores reconciliados com a descoberta por arquivo, incluindo vazios, IBGE e BCB. |
| AC16 | PASS | 66 testes aprovados, incluindo os 33 anteriores. |
| AC17 | PASS | Ruff lint e formato, três hooks pre-commit e pip check passaram. |
| AC18 | PASS | Cobertura com ramificações, duração, pico residente e bytes registrados neste relatório. |
| AC19 | PASS | Evidências adicionadas aos IDs relacionados. Matrizes e critérios práticos preservados. |
| AC20 | PASS | Hashes originais e notebooks conferidos novamente. F06.2 PENDING. |

Criados `src/fpip/extract/{__init__,manifest,transport,readers,task}.py`, `tests/test_extraction.py`, `tests/test_transport.py` e este relatório. Alterados `src/fpip/{cli,config,pipeline}.py`, status, checklist e matrizes. A F06.2 poderá consumir o `ExtractionResult` após autorização. O acesso HTTP real, a autorização para redistribuir dados e os resultados da transformação permanecem pendentes.
