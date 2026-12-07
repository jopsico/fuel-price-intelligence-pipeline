# F06.0 · Infraestrutura central

**06/12/2026 · READY FOR REVIEW · 15 PASS, 0 FAIL, 0 NOT VERIFIED.** O proprietário aprovou a F05 nesta data. A infraestrutura foi verificada com a .venv existente, Python 3.13.2. As tarefas sintéticas pertencem à suíte. A CLI disponibiliza ajuda e versão, valida a configuração de run e informa a indisponibilidade do ETL integral.

- `config.py` resolve caminhos relativos à raiz configurada, valida insumos e impede sobreposição dos destinos com áreas protegidas. O TOML indicado e as variáveis `FPIP_*` contêm os ajustes locais. Os padrões do pacote são publicáveis. A infraestrutura lê apenas as chaves reconhecidas.
- `core.py`, `pipeline.py` e `errors.py` definem Task, contexto, contratos, estados, encadeamento e falhas tipadas. Resultados carregam referências e contagens. O pipeline conserva o resultado de cada etapa por identidade até seu consumidor.
- `events.py` escreve um JSONL exclusivo por UUID, em `reports/execution` por padrão. Eventos registram estados, níveis, duração e contagens sem copiar caminhos, conteúdo das entradas ou mensagens das exceções. O arquivo fica no diretório local configurado. O handler pertence à tentativa.
- `cli.py` distingue uso informativo (0), execução integral indisponível (1) e configuração inválida (2).

Verificação com `.venv/Scripts/python.exe`: `-m ruff check src tests`, `-m ruff format --check src tests`, `-m pytest --cov=fpip --cov-report=term-missing`, `-m pre_commit run --files` com os 13 arquivos Python de src e tests, e `-m pip check`. A coleta inicial encontrou uma anotação de tipo avaliada em tempo de importação. O adiamento da avaliação corrigiu o erro e a suíte passou.

| Critério | Estado | Evidência |
|---|---|---|
| AC01 | PASS | F05 aprovada pelo proprietário em 06/12/2026. F06.0 autorizada e executada. |
| AC02 | PASS | Config imutável, precedência CLI → FPIP_* → TOML → padrões, competências e proteção de destinos. 13 casos em test_config.py. |
| AC03 | PASS | Core define RunContext, Artifact, resultados por etapa, status e UUID. Pipeline valida tipo, execução e contagem do resultado. |
| AC04 | PASS | Task abstrata requer execute. Tarefas sintéticas implementam a interface e são injetadas por composição. |
| AC05 | PASS | Pipeline.run executa em ordem e interrompe as dependências quando necessário. |
| AC06 | PASS | Teste de integração verifica identidade de ExtractedBatchSet e TransformedProducts. O carregamento recebe a contagem efetivamente transformada. |
| AC07 | PASS | UUID, sequência, estados, níveis e duração conferidos em sucesso, diagnóstico, falha e KeyboardInterrupt. |
| AC08 | PASS | JSONL por tentativa com campos controlados, filtro, exclusividade do arquivo e encerramento do handler. |
| AC09 | PASS | PipelineError conserva causa e etapa. Interrupção mantém a exceção. Falha de log no desfecho preserva a causa original. |
| AC10 | PASS | Ajuda e versão preservadas. run retorna 1 para configuração válida com execução indisponível e 2 para configuração inválida. |
| AC11 | PASS | 33 casos aprovados, incluindo os quatro do bootstrap. |
| AC12 | PASS | Ruff lint, Ruff format --check e três hooks pre-commit passaram nos 13 arquivos Python. |
| AC13 | PASS | pytest-cov mediu 96% com ramificações, 297/306 linhas executáveis. A execução de CLI em subprocesso foi testada fora da medição automática de subprocessos. |
| AC14 | PASS | Matrizes registram evidências pontuais e distinguem demonstração de atendimento integral. IDs e estados de aceite preservados. |
| AC15 | PASS | SHA-256 dos cinco snapshots e dos sete notebooks verificados. F06.1 permanece pendente. |

RF-022 a RF-025, RNF-004, RNF-008 e RNF-009 têm evidência no recorte de infraestrutura. REQ-001 a REQ-005 e REQ-008 possuem evidência parcial de entrega. O aceite integral dos requisitos depende do ETL real e dos critérios da F03. [Matriz de requisitos](../requirements/REQUIREMENTS_TRACEABILITY_MATRIX.md) · [Matriz acadêmica](../TRACEABILITY_MATRIX.md)

A extração real, a persistência dos produtos e os ensaios de retomada sobre versões completas pertencem aos incrementos autorizados posteriormente. A infraestrutura está pronta para revisão e para receber as tarefas de F06.1 após autorização.
