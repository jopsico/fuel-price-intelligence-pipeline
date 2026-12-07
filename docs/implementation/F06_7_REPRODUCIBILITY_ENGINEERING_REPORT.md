# F06.7 · Reprodução e controles de engenharia

**07/12/2026 · READY FOR REVIEW · 16 PASS, 0 FAIL, 0 NOT VERIFIED no escopo local.** O proprietário aprovou a F06.6 e autorizou a F06.7. O aceite formal da F06.7 permanece pendente. [Registro das decisões](../DECISIONS.md)

## Critérios

| ID | Resultado | Evidência observada |
| --- | --- | --- |
| AC01 | PASS | Aceite da F06.6 registrado em 07/12/2026, com 18 PASS, 198 testes de projeto, 43 casos acadêmicos e 195 competências integrais. |
| AC02 | PASS | 126 candidatos revisados individualmente antes da baseline. Sete JSONs derivados reais ficaram fora do índice, resultando em 119 arquivos na baseline. Exclusões e conteúdo versionado conferidos. |
| AC03 | PASS | Baseline funcional `1a157b9` e reprodução e controles de engenharia `0230298`. Mensagens, diffs e identidade Git preexistente conferidos. |
| AC04 | PASS | `push`, `clone`, `fetch` e `pull --ff-only` de revisões reais em remoto bare privado local. `git fsck --full` passou na origem e no bare. |
| AC05 | PASS | DVC 3.67.1, remoto de arquivos local externo à árvore Git e configuração de máquina em `.dvc/config.local` ignorada pelo Git. |
| AC06 | PASS | Cinco ponteiros `.dvc` versionados, com MD5 e tamanho. Os SHA-256 de referência constam no manifesto de aquisição. |
| AC07 | PASS | `dvc push` armazenou cinco objetos de entrada e, posteriormente, dez objetos de saída no remoto privado local. |
| AC08 | PASS | `dvc pull` restaurou cinco snapshots em clone isolado com cache inicialmente ausente. Os cinco SHA-256 coincidiram com o manifesto. |
| AC09 | PASS | `dvc repro --force --no-run-cache reproduce` chamou `fpip run --mode local` e concluiu com sucesso. `dvc status reproduce` confirmou o lock atualizado no clone. |
| AC10 | PASS | Os cinco produtos equivalem à referência da F06.5. O verificador conferiu os hashes dos dois manifestos e dos sete artefatos de cada execução antes da comparação. |
| AC11 | PASS | Build isolado de sdist e wheel a partir de clone limpo. Wheel instalado em venv nova com wheels locais e restrições Windows. Importação, CLI fora do clone, `pip check` e 198 testes sintéticos passaram. |
| AC12 | PASS | Hook externo `check-json` fixado por SHA. A fixture inválida foi bloqueada com código 1. A correção e a execução geral passaram. |
| AC13 | PASS | YAML do workflow validado localmente, com ações fixadas por SHA e matriz Windows/Linux. Build, instalação, CLI, Ruff, pip e pytest com cobertura validados localmente no Windows. Resolução Linux e GitHub Actions remota seguem NOT VERIFIED. |
| AC14 | PASS | 198 testes de projeto, 43 casos acadêmicos, Ruff check, Ruff format --check, pre-commit e pip check aprovados. |
| AC15 | PASS | Cobertura de produção com ramificações de 92,37830320%. Checklist, plano e matrizes reconciliados com 208 conteúdos, 239 IDs e 63 critérios TA. |
| AC16 | PASS | SHA-256 dos cinco originais e dos sete notebooks conferidos contra seus registros históricos. Git e DVC apontaram apenas para destinos privados locais. Nenhuma publicação externa. |

## Git e privacidade

| Revisão | Mensagem | Escopo conferido |
| --- | --- | --- |
| `1a157b9` | Consolida baseline funcional e evidencias academicas do FPIP | Código, testes, documentação e metadados revisados da baseline. |
| `0230298` | Configura reproducao offline, restauracao DVC e controles de engenharia | 14 arquivos, 111 inserções e nove remoções. Inclui estágio DVC, cinco ponteiros, parâmetros, workflow, hook e guia. |

O remoto `fpip-local` é bare e usa caminho absoluto local. No clone de sincronização, o HEAD começou em `1a157b9`. Após `git fetch origin`, HEAD continuou em `1a157b9` e `origin/main` avançou para `0230298`. `git pull --ff-only` avançou HEAD para `0230298` com árvore limpa. Um clone separado serviu à restauração DVC. `git status`, `git diff --stat`, `git show` e `git log` registraram estado, escopo e histórico. `git fsck --full` retornou 0 e sinalizou objetos avulsos no repositório de trabalho.

A revisão abrangeu credenciais, chaves, caminhos pessoais, identificação real, dados privados e material acadêmico. Os identificadores usados nos testes são fictícios. Os originais, derivados reais, notebooks, logs, caches, configuração de máquina e relatório de bootstrap com caminhos privados ficaram nas áreas locais ignoradas. O manifesto de aquisição contém metadados de origem e integridade. A autoria real está no Git local. Os caminhos dos remotos e a identidade Git não integram o relatório.

## DVC e reprodução

`dvc add` e `dvc push` foram executados sobre cópias conferidas dos cinco snapshots em um clone dedicado. Somente os ponteiros foram transferidos para o repositório de trabalho. Um segundo clone iniciou sem cache, restaurou os cinco arquivos via `dvc pull` e conferiu tamanho e SHA-256 pelo [manifesto](../../reports/discovery/acquisition_manifest.json). O armazenamento exige acesso local autorizado ao diretório privado fora do repositório.

| Arquivo | SHA-256 restaurado e conferido |
| --- | --- |
| `anp/ca-2025-01.zip` | `674d69b09a1e6571e39b2fceedeed1d3b12d21e097bcec11d2d93ba7f7370a09` |
| `anp/ca-2025-02.zip` | `73faa3197a3813baa8c057b13045ea4cd799c45e51957b5094be90558f95258a` |
| `anp/ca-2026-01.zip` | `e2799f8241cb2ae9cd8e67a6116ddc990115f95c66ba08d9a573a322190562f3` |
| `ibge/municipalities.json` | `cf005d0277172793bc3c3409a926aeae307dff6a3468d75c7edf8ffb7b49cf7a` |
| `bcb/ipca_2025-01_2026-06.json` | `122eeca0b64928121f7559310cb38cf20469bd5f5444883e798f38f5a51ec014` |

TA-026 e C-PRJ-001 também usaram duas revisões fictícias. A primeira, `a4981b57791a00a5239cd7c904829ceee2324dee1209edc5d89e3422e048316f`, foi recuperada em outro diretório pelo seu ponteiro e conferida byte a byte por SHA-256. A segunda tem SHA-256 `db2aef677d2513521ea8703a5595f5b08e02e0279a8094de9671d4a48d66a9ef`.

O [estágio](../../dvc.yaml) usa o orquestrador Python, o manifesto local, os cinco snapshots, o código, a especificação do pacote, as restrições e o período de 2025-01 a 2026-06. O [lock](../../dvc.lock) registra os dois destinos canônicos. Os eventos operacionais ficam fora das saídas versionadas. A execução `5d078ca9-0d57-4aa8-b715-6632bed1b173` foi comparada à referência `b1c74807-80e4-4e01-a2e9-09b9626539ce`. A política de fim de linha do Git preserva os bytes do manifesto e dos arquivos de código usados como dependências.

| Produto | Registros equivalentes | Comparação |
| --- | ---: | --- |
| DP-01 | 1.227.029 | Três partições Parquet, esquemas com metadados e igualdade de dados após validar e retirar a coluna de execução. |
| DP-02 | 86.304 | CSV idêntico após substituir o UUID da execução. |
| DP-03 | 319.450 | CSV idêntico após substituir o UUID da execução. |
| DP-04 | 14.458 | CSV idêntico após substituir o UUID da execução. |
| DP-05 | 56.442 | Esquema e métricas equivalentes após validar e retirar os IDs de execução das métricas. Eventos de tarefa são evidência operacional. |

[Verificador de publicações](../../scripts/verify_reproduction.py)

## Instalação, hook, CI e qualidade

- Python 3.13.2, instalação local a partir do wheel `fpip-0.1.0-py3-none-any.whl` com `--no-index`, restrições Windows e venv nova. A CLI respondeu `fpip 0.1.0` fora do clone. O build isolado produziu sdist e wheel. O clone usado para a suíte não tinha notebooks nem snapshots. [Guia de instalação e reprodução](../../README.md)
- Hook `check-json` de `pre-commit-hooks` fixado em `cef0300fd0fc4d2a87a85fa2093c6b283ea36f4b` (v5.0.0), confirmado no Git do cache isolado. A verificação de conteúdo usa o parser JSON. A fixture inválida retornou 1 e a correção passou. Os três hooks locais existentes passaram com o externo. Os hooks Ruff mantêm o foco no código mantido. Os scripts históricos de descoberta ficaram fora desse controle após a primeira varredura identificar formatação legada.
- O workflow usa restrições Windows no runner Windows e dependências diretas fixadas no Linux. O gate de 90% usa cobertura com ramificações. O Windows verificou as operações reproduzíveis localmente. GitHub Actions e resolução Linux seguem NOT VERIFIED até a fase autorizada. [Workflow](../../.github/workflows/ci.yml)
- `pytest --cov=fpip --cov-branch --cov-fail-under=90`: 198 aprovados em clone limpo com o wheel instalado. Agregado de linhas e ramificações **92,37830320%**. Linhas 2.623/2.771 e ramificações 698/824. O gate usa o agregado. `pytest examples/academic`: 43 aprovados, com um aviso do ZeroMQ sobre a thread seletora no Windows. Ruff check, Ruff format --check, pre-commit e pip check passaram.
- A invocação inicial de pre-commit encontrou variáveis Git temporárias incompletas. A repetição com ambiente de processo ajustado usou o cache privado. O build isolado precisou de um diretório temporário privado cujo caminho não contém o trecho interpretado como variável pelo setuptools. Ambas as verificações foram concluídas.

## Currículo e pendências

**208 conteúdos · A 127 · B 73 · C 8.** 204 integrais, zero parciais, quatro adiados com evidência integral pendente. A F06.7 fechou nove dos 13 IDs remanescentes da F06.6. Evidência individual registrada para C-DAD-022, C-DAD-023, C-QA-001, C-QA-005, C-QA-007, C-QA-009, C-QA-024, C-QA-040 e C-PRJ-001. [Matriz curricular](../TRACEABILITY_MATRIX.md) · [Checklist](../COURSE_CHECKLIST.md) · [Plano acadêmico](../requirements/ACADEMIC_DEMONSTRATION_PLAN.md) · [Matriz de requisitos](../requirements/REQUIREMENTS_TRACEABILITY_MATRIX.md)

| ID | Fase responsável | Evidência pendente |
| --- | --- | --- |
| C-DAD-027 | F07 | Executar workflow no GitHub mediante autorização e registrar ID ou URL, status e logs de lint e testes. |
| C-QA-039 | F07 | Observar a rejeição remota de revisão sintética com falha conhecida e hook local omitido e a aprovação após correção. Requer autorização. |
| C-QA-002 | F09 | Conferir URL e conteúdo da entrega publicada após autorização. |
| C-QA-010 | F09 | Conferir a referência publicada pelo push externo autorizado. |

Sem bloqueio técnico local. A execução remota, a resolução Linux na CI e a publicação dependem das autorizações posteriores. A F06.7 permanece submetida ao aceite do proprietário.
