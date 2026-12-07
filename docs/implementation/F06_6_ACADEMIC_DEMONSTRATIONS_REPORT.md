# FPIP · F06.6 · Demonstrações acadêmicas

O resultado vigente está na [remediação final](#remediação-final--07122026). As seções anteriores preservam as duas verificações anteriores.

## Registro inicial

**07/12/2026 · IN PROGRESS · 15 PASS, 3 FAIL, 0 NOT VERIFIED nos critérios da fase.** O proprietário aprovou formalmente a F06.5 e autorizou a F06.6 em 07/12/2026. A entrega acadêmica está prevista para 10/12/2026. Os exercícios concluídos estão disponíveis para revisão. As pendências atribuídas à F06.6 impedem o estado READY FOR REVIEW. [Estado do projeto](../PROJECT_STATUS.md)

## Reconciliação curricular

| Etapa | Integral | Parcial | Sem evidência registrada | Total |
| --- | ---: | ---: | ---: | ---: |
| Base da F06.5 | 34 | 4 | 170 | 208 |
| Após recuperação, antes dos novos exercícios | 62 | 4 | 142 | 208 |
| Após as verificações da F06.6 | 184 | 13 | 11 | 208 |

| Modalidade | Integral | Parcial | Sem evidência nesta fase | Adiado | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| A · Aplicação funcional | 111 | 11 | 1 | 8 | 131 |
| B · Demonstração executável | 65 | 2 | 0 | 2 | 69 |
| C · Fundamentação técnica | 8 | 0 | 0 | 0 | 8 |
| **Total** | **184** | **13** | **1** | **10** | **208** |

A última linha da primeira tabela conta os dez itens adiados entre as onze competências sem evidência técnica suficiente. A matriz mantém a modalidade, situação, objeto, evidência, verificação e responsabilidade de cada ID. O estado de aceite formal permanece separado. Os 239 IDs e os 63 critérios práticos foram preservados. [Matriz curricular](../TRACEABILITY_MATRIX.md) · [Critérios práticos](../requirements/ACCEPTANCE_CRITERIA.md)

A recuperação reconciliou os testes de extração, transporte, transformação, carga e configuração com o relatório de bootstrap e os artefatos de instalação. Foram recuperados estes **28 IDs**.

`C-DAD-001`, `C-DAD-016`, `C-DAD-032`, `C-DAD-044`, `C-DAD-048`, `C-FUN-003`, `C-MOD-001`, `C-MOD-002`, `C-MOD-004`, `C-MOD-020`, `C-MOD-023`, `C-MOD-024`, `C-MOD-025`, `C-MOD-027`, `C-MOD-030`, `C-OO-006`, `C-OO-010`, `C-OO-016`, `C-OO-019`, `C-OO-022`, `C-OO-026`, `C-OO-036`, `C-OO-037`, `C-PAC-001`, `C-QA-011`, `C-QA-012`, `C-QA-021`, `C-QA-036`.

## Execução e complementação

A produção ganhou a verificação comportamental de formatos, leitura parcial e preservação de ordem, transporte substituível, opções padrão e explícitas, escrita textual, logs e composição do decorador funcional. A mudança em código de produção se limitou aos imports internos relativos de `EventLog`, exercitados pelo consumidor em processo separado e pelas regressões do ETL. A suíte sintética de ponta a ponta confirmou novamente os cinco produtos, suas contagens, contratos, hashes e isolamento após falha. Os ensaios reais anteriores foram suficientes para a linha-base de dados. [Relatório da carga integral](F06_5_LOAD_END_TO_END_REPORT.md)

| Evidência temática | Resultado observado |
| --- | --- |
| Dados, argumentos e regex | `test_dados.py` validou argumentos rejeitados, delimitadores, CEP, limites de correspondência, dotenv isolado, gráfico de duas observações e diagnóstico de registros. |
| Objetos e padrões | `test_objetos.py` cobriu os cinco cenários de Delivery Pro da célula A03 81, recarga, fallback, Observer e contrato uniforme de pagamento. A lista conceitual e o exemplo em código de pagamentos da A03 divergem quanto a moeda e transferência. A fixture exercita ambos. |
| Decoradores | `test_decoradores.py` verificou ordem, assinatura, exceções, cache e recomputação, retry com pausas injetadas e limitador na fronteira. O teste de timeout observou a tarefa em execução até seu evento de liberação. |
| Imports, distribuição e IPython | `test_ambiente.py` verificou conflitos de importação, metadados, instalação a partir da distribuição fonte, modo editável e remoção do pacote sintético. O ensaio de instalação usou diretório temporário sem chaves no prefixo ou na área de build, após a rejeição desses caminhos pelo setuptools. |
| Ferramentas e Git | `test_ferramentas.py` verificou diagnósticos de Ruff, Black, isort, Flake8, Pylint, Mypy e Bandit, além de índice, working tree e instalação e execução dos hooks em Git temporário. |
| Fundamentação C | Os oito objetos foram confrontados com as células A02 1 e 2 e documentados individualmente. |

A medição `%%time` em IPython 9.19.1 verificou CPU e tempo de parede, além de versão e chamada do FPIP fora da raiz. O processo do kernel Jupyter separado parou em `KernelManager.start_kernel` e foi encerrado pelo limite de 15 s. Por isso C-OO-008 e C-MOD-029 permanecem parciais. [Guia das demonstrações](../../examples/academic/README.md) · [Fundamentação C](F06_6_ACADEMIC_NOTES.md)

```powershell
$p = '.\.venv\Scripts\python.exe'
& $p -m pytest examples/academic -q -s
& $p -m pytest --cov=fpip --cov-branch --cov-report=term --cov-report=json:.bootstrap/f066-coverage.json
& $p -m ruff check src tests examples/academic
& $p -m ruff format --check src tests examples/academic
& $p -m pip check
$env:PRE_COMMIT_HOME = Join-Path (Get-Location).Path '.bootstrap\pre-commit'
$files = @(rg --files src tests examples/academic -g '*.py')
& $p -m pre_commit run --files @files
```

Em Python 3.13.2, passaram **193 testes de produção e regressão** (181 anteriores e 12 novos) e **36 casos acadêmicos** executados à parte, cada um com código de saída zero. A cobertura de produção foi **92,37193764%**, com 2.620 de 2.768 linhas e 698 de 824 ramificações. Ruff 0.17.6, pre-commit 4.7.0 e `pip check` passaram. Os cinco snapshots e os sete notebooks coincidiram com os SHA-256 da descoberta.

## Pendências por ID

| ID | Situação | Responsável | Motivo |
| --- | --- | --- | --- |
| C-FUN-004 | PARCIAL | F06.6 · decisão de escopo | O impacto monetário de R$ 0,20 foi verificado. Uma medida de variação temporal não consta nos contratos e exige decisão. |
| C-DAD-022 | ADIADO | Versionamento autorizado | O ramo atual não tem histórico; a fase veda criação de commits e a competência exige inspecionar dois. |
| C-DAD-023 | PARCIAL | F06.7 | A instrução local tem prova ponta a ponta; falta repetir o guia da versão atual em instalação limpa. |
| C-DAD-027 | ADIADO | Validação remota autorizada | Workflow conferido localmente; faltam ID/URL e logs de execução remota. |
| C-DAD-060 | SEM EVIDÊNCIA | F06.6 · decisão de escopo | O núcleo valida e preserva a proveniência. O plano pede mascaramento por re.sub em uma aplicação funcional sem destino aprovado. |
| C-DAD-061 | PARCIAL | F06.6 · decisão de escopo | Validação funcional usa fullmatch e preserva o contrato; re.match e seus limites foram exercitados na demonstração. |
| C-OO-008 | PARCIAL | F06.6 · kernel Jupyter offline | Magia %%time executada na shell IPython fora da raiz. Versão, chamada, CPU e tempo de parede foram verificados. O kernel Jupyter separado não concluiu neste ambiente. |
| C-OO-021 | PARCIAL | F06.6 · decisão de escopo | Há compreensão de listas na projeção de colunas; a coleção de rótulos de bandeira deve permanecer literal, inclusive em DP-03. |
| C-OO-032 | PARCIAL | F06.6 · decisão de escopo | Strategy executada no transporte e em Delivery Pro, mas a normalização aprovada tem um critério único por campo. |
| C-MOD-017 | PARCIAL | F06.6 · decisão de escopo | Consumo pela interface pública e __all__ verificados; a tarefa curricular exige reexportação funcional adicional sem API aprovada para esse fim. |
| C-MOD-029 | PARCIAL | F06.6 · kernel Jupyter offline | Magia %%time executada na shell IPython fora da raiz. Versão, chamada, CPU e tempo de parede foram verificados. O kernel Jupyter separado não concluiu neste ambiente. |
| C-PAC-010 | PARCIAL | F06.6 · decisão de escopo | Configuração opcional sem variável comprovada; não há chave de ambiente obrigatória na configuração aprovada. |
| C-QA-001 | ADIADO | Versionamento autorizado | A demonstração exige histórico distribuído com revisões; criação de commits não foi autorizada. |
| C-QA-002 | ADIADO | F09 | Exige conferir URL e conteúdo da entrega publicada. |
| C-QA-005 | ADIADO | Versionamento autorizado | Fetch e pull de duas revisões exigem histórico prévio ou commits novos; não há histórico disponível e os commits estão vedados. |
| C-QA-006 | PARCIAL | Versionamento autorizado | Git init e main confirmados; clone com histórico depende de revisões autorizadas. |
| C-QA-007 | PARCIAL | Versionamento autorizado | Resumo e patch foram observados, e a branch atual não tem histórico. |
| C-QA-009 | ADIADO | Versionamento autorizado | Identidade e mensagem exigem revisão de um commit existente ainda indisponível. |
| C-QA-010 | ADIADO | F09 | A referência publicada só poderá ser verificada após autorização. |
| C-QA-024 | ADIADO | F06.7 | Configuração atual usa hooks locais. Execução de hook externo com revisão fixada depende de artefato disponível no controle de reprodução. |
| C-QA-038 | PARCIAL | Versionamento autorizado | A regressão passa no lint e falha no hook pytest. O retorno foi verificado sem autorização para executar commit. |
| C-QA-039 | ADIADO | Validação remota autorizada | A rejeição remota de revisão sintética ainda exige execução autorizada. |
| C-QA-040 | PARCIAL | F06.7 | O ambiente atual reproduz fixtures; instalação limpa da versão atual pertence à reprodução definitiva. |
| C-PRJ-001 | ADIADO | F06.7 | O ensaio prévio de fixture não cobre restauração e reprodução do estágio definitivo dos dados originais. |

## Critérios da F06.6

| ID | Resultado | Evidência |
| --- | --- | --- |
| AC01 | PASS | Aceite da F06.5 registrado em 07/12/2026. |
| AC02 | PASS | 28 competências recuperadas com referência a execução ou artefato. |
| AC03 | FAIL | Sete aplicações funcionais da F06.6 seguem com evidência parcial ou pendentes de decisão de escopo. |
| AC04 | FAIL | Os dois cenários que exigem kernel Jupyter separado têm evidência parcial. |
| AC05 | PASS | Oito competências C revisadas com objetos e limites técnicos. |
| AC06 | PASS | Cinco módulos temáticos e instruções por módulo e cenário. |
| AC07 | PASS | 36 casos locais executados com as respectivas asserções. |
| AC08 | PASS | Casos de sucesso e falha, metadados, limites, efeitos e resultados observáveis verificados nas demonstrações executadas. |
| AC09 | PASS | 193 testes de produção, incluindo os 181 anteriores, e 36 casos acadêmicos aprovados. |
| AC10 | PASS | Ruff lint e format, pre-commit e pip check aprovados. |
| AC11 | PASS | 92,37193764% de cobertura combinada de produção em execução separada. |
| AC12 | PASS | As regressões sintéticas preservam comportamento, schemas e composição dos cinco produtos. |
| AC13 | PASS | As 208 linhas reconciliam com as modalidades e situações consolidadas. |
| AC14 | PASS | 239 IDs e 63 critérios práticos preservados. |
| AC15 | PASS | Cada dependência posterior ou de autorização tem responsável e justificativa por ID. |
| AC16 | FAIL | Restam nove pendências de demonstração atribuídas à F06.6. |
| AC17 | PASS | Cinco snapshots e sete notebooks preservados por SHA-256. |
| AC18 | PASS | F06.7 permanece PENDING. Nenhum dataset, commit ou artefato foi publicado externamente. |

## Arquivos e encaminhamento

- Produção e testes · `src/fpip/events.py`, `tests/test_academic_contracts.py`.
- Demonstrações · `examples/academic/README.md`, `test_dados.py`, `test_objetos.py`, `test_decoradores.py`, `test_ambiente.py` e `test_ferramentas.py`.
- Rastreabilidade · `docs/PROJECT_STATUS.md`, `docs/COURSE_CHECKLIST.md`, `docs/TRACEABILITY_MATRIX.md`, `docs/requirements/ACADEMIC_DEMONSTRATION_PLAN.md`, `docs/requirements/REQUIREMENTS_TRACEABILITY_MATRIX.md`, `docs/requirements/ACCEPTANCE_CRITERIA.md`, as notas C e este relatório.

O ETL e a suíte de produção estão aptos à revisão. A transição para F06.7 depende da resolução das pendências da F06.6 e da autorização do proprietário.

## Revisão direcionada — 07/12/2026

**Estado vigente · IN PROGRESS · 16 PASS, 2 FAIL, 0 NOT VERIFIED.** O proprietário autorizou esta remediação sem alterar as modalidades. A revisão partiu de 184 competências integrais, 13 parciais e 11 sem evidência técnica suficiente. Os resultados do primeiro ensaio permanecem no registro acima.

### Reavaliação dos critérios

| ID | Antes | Agora | Evidência vigente |
| --- | --- | --- | --- |
| AC01 | PASS | PASS | Aceite formal da F06.5 já registrado. |
| AC02 | PASS | PASS | As 28 recuperações foram preservadas. A triagem atual leu somente as 24 pendências. |
| AC03 | FAIL | FAIL | Três das sete aplicações A foram completadas. Quatro aguardam decisão individual. |
| AC04 | FAIL | PASS | Os dois cenários foram executados em processo ipykernel separado. Os exercícios com dependências posteriores estão identificados por ID. |
| AC05 | PASS | PASS | As oito fundamentações C permanecem registradas. |
| AC06 | PASS | PASS | O guia inclui a execução do kernel e das verificações Git direcionadas. |
| AC07 | PASS | PASS | 36 casos no sandbox e três casos locais autorizados fora do sandbox. |
| AC08 | PASS | PASS | Novos oráculos validam limites do CNPJ, reexportação, troca de Strategy, clone, hook e protocolo Jupyter. |
| AC09 | PASS | PASS | 198 casos do projeto e 39 casos acadêmicos aprovados no conjunto das execuções. |
| AC10 | PASS | PASS | Ruff lint, Ruff format, pre-commit e pip check retornaram sucesso. |
| AC11 | PASS | PASS | Cobertura de produção de 92,37830320%. |
| AC12 | PASS | PASS | A suíte sintética revalidou a carga dos cinco produtos, os hashes e o fluxo de publicação. |
| AC13 | PASS | PASS | 208 conteúdos reconciliados pela modalidade original e situação vigente. |
| AC14 | PASS | PASS | 239 IDs acadêmicos e 63 critérios práticos preservados. |
| AC15 | PASS | PASS | Dependências por fase e pendências de versionamento identificadas abaixo. |
| AC16 | FAIL | FAIL | Quatro aplicações A ainda dependem de decisão do proprietário. |
| AC17 | PASS | PASS | Cinco snapshots e sete notebooks preservados por SHA-256. |
| AC18 | PASS | PASS | F06.7 segue PENDING. Os ensaios Git se limitaram a repositórios sintéticos sem commits. |

### Sete aplicações funcionais

Todas permanecem na **modalidade A aprovada**. As propostas A → B são individuais e aguardam decisão.

| ID e conteúdo | Comportamento exigido e motivo inicial | Aplicação funcional e impacto | Demonstração executável alternativa | Resultado e recomendação |
| --- | --- | --- | --- | --- |
| C-FUN-004 · Operações | Calcular e conferir variação de preço. A evidência anterior cobre diferença monetária de R$ 0,20 entre nominal e real. A comparação temporal com uma medida própria está fora do produto aprovado. | Calcular variação mensal no consumo de DP-02 exigiria escolher a medida, o pareamento entre meses, o tratamento de lacunas e a interface de saída. | Ler duas linhas sintéticas de DP-02 do mesmo grão, com 5,00 e 5,50. Conferir diferença de 0,50, variação de 10% e o caso de base zero. | PARCIAL. Recomendo autorizar A → B para exercitar operações com Decimal sem acrescentar uma medida ao ETL. |
| C-DAD-060 · Substituição com `re.sub` | Mascarar identificador e distinguir ponto literal de outros separadores. O log em produção contém campos controlados e o histórico conserva a origem. | Uma máscara funcional faria sentido em uma futura projeção de divulgação com campos e destino autorizados. Aplicá-la na origem mudaria a linhagem. | Em identificadores fictícios, trocar pontos por asteriscos com padrão escapado e conferir o resultado quando houver X, hífen ou barra no lugar. | SEM EVIDÊNCIA. Recomendo autorizar A → B. |
| C-DAD-061 · Validação com `re.match` | Validar o texto inteiro, os limites e os escapes. A prova anterior usava `fullmatch` no núcleo. | `normalize_cnpj` passou a usar `Pattern.match` com âncoras estritas e o mesmo corpo de regex. O conjunto de entradas aceitas e os diagnósticos foram preservados. | Exercício isolado com os mesmos casos de prefixo, sufixo e ponto falso. | INTEGRAL. Manter A. Casos adicionais passam em `test_cnpj_format_and_check_digits`. |
| C-OO-021 · Compreensão de listas | Normalizar uma coleção de rótulos e conferir a lista resultante. A busca geográfica normaliza chaves individuais e DP-03 conserva os rótulos literais. | Uma operação em lote teria utilidade em nova interface de consulta municipal. Mudar os rótulos persistidos alteraria os contratos existentes. | Aplicar `geographic_search` em uma compreensão sobre três localidades sintéticas, incluindo texto em branco. Conferir, em ordem, `["sao luis", None, "boa vista"]` e a preservação da entrada. | PARCIAL. Recomendo autorizar A → B. |
| C-OO-032 · Strategy | Trocar uma estratégia pela mesma interface. A descrição no plano acadêmico cita normalização. O plano de implementação e DEC042 localizam a troca no transporte. | A Factory existente alterna local e HTTP simulado pelas estratégias aprovadas. O mesmo parser valida o mesmo registro nos dois caminhos. Nenhuma política de normalização foi criada. | Escolher estratégias alternáveis de normalização acadêmica ou executar preferência e fallback em Delivery Pro. | INTEGRAL. Manter A no objeto aprovado `extract.transport` e manter o exemplo B separado. |
| C-MOD-017 · Interface pública e reexportação | Conferir import público, reexportação e `__all__` em processo independente. Antes, a evidência mostrava só a API de versão. | `fpip.load.current` reexporta o leitor existente do ponteiro local. A carga utiliza a mesma referência. A API é aditiva e o formato do ponteiro foi preservado. | Reexportar a leitura de um objeto fictício de um submódulo em pacote temporário e inspecionar `__all__`. | INTEGRAL. Manter A. O consumidor fora da raiz leu um ponteiro sintético. |
| C-PAC-010 · Chave de ambiente ausente | Observar ausência opcional e obrigatória. A configuração vigente usa padrões e precedência, sem variável de ambiente obrigatória. | Uma variável obrigatória mudaria o contrato de configuração e a execução padrão offline. | Usar mapeamento sintético isolado. Conferir `get` com padrão, `KeyError` em indexação obrigatória ausente e o valor após preenchimento. | PARCIAL. Recomendo autorizar A → B. |

### Jupyter e Git local

A sondagem confirmou Python 3.13.2 da `.venv`, ipykernel 7.4.0, jupyter-client 8.10.0, IPython 9.19.1, PyZMQ 27.3.0, Tornado 6.6.2, jupyter-core 5.9.1 e traitlets 5.16.1. O kernelspec `python3` foi consultado. A execução corrigida escolhe explicitamente `sys.executable -m ipykernel_launcher` com arquivo de conexão em diretório temporário e endereço `127.0.0.1`.

No sandbox, o teste de bind TCP simples funcionou, mas `zmq.Context()` retornou `Permission denied` antes da escolha do transporte TCP ou IPC. A pilha de `KernelManager.start_kernel` parou no `socketpair` do loop Proactor, inclusive com diretório de runtime gravável. Isso motivou a execução local autorizada fora do sandbox. O teste limita a prontidão a 15 s, a execução a 10 s e o desligamento a 8 s. O fallback encerra somente o filho que ele abriu. O contexto de teste cuida do diretório temporário.

O protocolo retornou estado `ok`, sem mensagens de erro de célula. O kernel da própria `.venv` mostrou FPIP 0.1.0, retornou o preço sintético **4,50**, rejeitou uma entrada inválida, exibiu CPU e parede em `%%time` e encerrou com **código 0**. O PyZMQ emitiu aviso de compatibilidade do Proactor e usou um seletor auxiliar, sem mudança de política de sistema.

O sandbox também bloqueou o subprocesso MSYS de `git clone` e `git hook run` com `NtCreateDirectoryObject` e `0xC0000022`. No ensaio local autorizado, o clone da fixture ficou em `main` com histórico vazio. O Git invocou o hook instalado, observou retorno 1 na regressão de pytest com lint limpo, e retorno 0 após a correção. Os ensaios não invocaram `git commit`. [Guia das demonstrações](../../examples/academic/README.md)

### Classificação das 24 pendências iniciais

Tipos usados nesta triagem · **1** evidência a complementar, **2** implementação ou demonstração ausente, **3** bloqueio técnico, **4** decisão do proprietário, **5** verificação legitimamente posterior. A coluna final lista também todos os IDs que seguem pendentes.

| ID | Tipo | Situação vigente e responsável |
| --- | ---: | --- |
| C-FUN-004 | 4 | PARCIAL · F06.6 · decidir a proposta individual de variação temporal. |
| C-DAD-022 | 4 | ADIADO · versionamento autorizado · exige duas revisões com diff e mensagens. |
| C-DAD-023 | 5 | PARCIAL · F06.7 · seguir o guia com instalação limpa da versão atual. |
| C-DAD-027 | 5 | ADIADO · F06.7 · workflow real, somente com autorização remota. |
| C-DAD-060 | 2 | SEM EVIDÊNCIA · F06.6 · exercício de máscara depende de decisão de modalidade ou de destino funcional aprovado. |
| C-DAD-061 | 1 | INTEGRAL · limites do CNPJ verificados no núcleo. |
| C-OO-008 | 3 | INTEGRAL · CPU e tempo de parede observados em ipykernel separado. |
| C-OO-021 | 4 | PARCIAL · F06.6 · decidir demonstração da coleção de rótulos. |
| C-OO-032 | 1 | INTEGRAL · troca de transporte conforme plano e DEC042. |
| C-MOD-017 | 1 | INTEGRAL · reexportação pública e consumo independente verificados. |
| C-MOD-029 | 3 | INTEGRAL · pacote importado e executado no ipykernel fora da raiz. |
| C-PAC-010 | 4 | PARCIAL · F06.6 · decidir demonstração de ausência de configuração obrigatória. |
| C-QA-001 | 4 | ADIADO · versionamento autorizado · exige histórico distribuído com revisões. |
| C-QA-002 | 5 | ADIADO · F09 · URL e conteúdo da entrega publicada. |
| C-QA-005 | 4 | ADIADO · versionamento autorizado · exige revisões para demonstrar fetch e pull. |
| C-QA-006 | 1 | INTEGRAL · inicialização e clone local da fixture, branch e estado inicial conferidos. |
| C-QA-007 | 4 | PARCIAL · versionamento autorizado · status e diff verificados, falta histórico de revisões. |
| C-QA-009 | 4 | ADIADO · versionamento autorizado · exige revisão existente para conferir identidade e mensagem. |
| C-QA-010 | 5 | ADIADO · F09 · referência publicada e verificação de push quando autorizadas. |
| C-QA-024 | 5 | ADIADO · F06.7 · prova de hook externo com revisão fixa em ambiente de reprodução. |
| C-QA-038 | 1 | INTEGRAL · retorno do hook invocado por Git verificado nos dois cenários. |
| C-QA-039 | 5 | ADIADO · F07 · verificar bloqueio e correção remotos depois de configurado o CI e autorizada sua execução. |
| C-QA-040 | 5 | PARCIAL · F06.7 · reprodução da versão atual em ambiente recém-preparado. |
| C-PRJ-001 | 5 | ADIADO · F06.7 · estágio definitivo e restauração com DVC. |

F08 revisará a rastreabilidade e as evidências produzidas. A revisão não encontrou ID técnico cuja primeira comprovação dependa exclusivamente dessa fase. Os itens de versionamento permanecem associados à autorização expressa de trabalhar com revisões, pois o ramo do FPIP ainda está sem histórico e esta fase veda a criação de commits.

### Consolidação e verificação

| Modalidade | Integral | Parcial | Sem evidência nesta fase | Adiado | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | 116 | 6 | 1 | 8 | 131 |
| B | 67 | 0 | 0 | 2 | 69 |
| C | 8 | 0 | 0 | 0 | 8 |
| **Total** | **191** | **6** | **1** | **10** | **208** |

Foram fechadas sete competências. Das 17 pendentes, quatro exigem decisão nesta fase. As onze sem evidência técnica suficiente incluem as dez adiadas. Os 208 conteúdos, 239 IDs e 63 critérios foram recontados.

```powershell
$p = '.\.venv\Scripts\python.exe'
& $p -m pytest --cov=fpip --cov-branch --cov-report=term --cov-report=json:.bootstrap/f066-remediation-coverage.json
& $p -m pytest examples/academic -q -s
& $p -m pytest examples/academic/test_jupyter.py examples/academic/test_ferramentas.py -k 'kernel_separado or clone_local_sem_commits or hook_pre_commit_invocado' -q -s
& $p -m ruff check src tests examples/academic
& $p -m ruff format --check src tests examples/academic
& $p -m pip check
$env:PRE_COMMIT_HOME = Join-Path (Get-Location).Path '.bootstrap\pre-commit'
$files = @(rg --files src tests examples/academic -g '*.py')
& $p -m pre_commit run --files @files
```

O terceiro comando foi executado fora do sandbox com autorização. Passaram **198 testes do projeto** (193 anteriores, quatro casos de CNPJ e um de Strategy). A suíte acadêmica contou **36 passes no sandbox e três passes no ensaio autorizado**, totalizando 39 casos. A cobertura de produção, medida separadamente, foi **92,37830320%** (2.623/2.771 linhas e 698/824 ramificações). Ruff, pre-commit e `pip check` passaram. A regressão sintética ponta a ponta revalidou os cinco produtos após a alteração equivalente do regex e a reexportação aditiva. O ETL real permaneceu na linha-base verificada da F06.5. Os hashes originais dos cinco snapshots e sete notebooks coincidiram.

Alterações · `src/fpip/transform/normalize.py`, `src/fpip/load/{__init__,task}.py`, `tests/test_normalize_fields.py`, `tests/test_transport.py`, `tests/test_academic_contracts.py`, `examples/academic/{README.md,test_jupyter.py,test_ferramentas.py}`, status, matriz, checklist, plano, critérios e este relatório.

**Decisão requerida.** O proprietário pode aprovar separadamente A → B para C-FUN-004, C-DAD-060, C-OO-021 e C-PAC-010 com os oráculos propostos. Se preferir manter algum em A, será necessário aprovar o objeto funcional descrito na tabela e seus limites de contrato. A fase permanece IN PROGRESS e a F06.7 permanece PENDING.

## Remediação final — 07/12/2026

**READY FOR REVIEW · 18 PASS, 0 FAIL, 0 NOT VERIFIED.** O proprietário aprovou em 07/12/2026 as quatro mudanças individuais A → B, registradas em DEC047–DEC050. O aceite formal da fase aguarda revisão. [Registro de decisões](../DECISIONS.md) · [Matriz curricular](../TRACEABILITY_MATRIX.md)

| Critério | Resultado | Evidência vigente |
| --- | --- | --- |
| AC01 | PASS | Aceite da F06.5 registrado. |
| AC02 | PASS | Evidências recuperadas preservadas. |
| AC03 | PASS | As aplicações A atribuídas à F06.6 estão verificadas. As quatro pendências reclassificadas pelo proprietário foram demonstradas em B. |
| AC04 | PASS | Demonstrações do escopo executadas, com evidência anterior do kernel separado preservada. |
| AC05 | PASS | Oito fundamentações C preservadas. |
| AC06 | PASS | Quatro casos integrados ao módulo acadêmico de dados. |
| AC07 | PASS | Quatro testes direcionados aprovados e execução acadêmica local revalidada. |
| AC08 | PASS | Oráculos verificam cálculo, máscara, ordem, cardinalidade, ausência e exceção. |
| AC09 | PASS | 198 testes do projeto reexecutados e 43 casos acadêmicos com evidência. |
| AC10 | PASS | Ruff lint e format, pre-commit e pip check aprovados. |
| AC11 | PASS | Cobertura de produção de 92,37830320%. |
| AC12 | PASS | A suíte do projeto passou e o núcleo ficou intacto nesta remediação. |
| AC13 | PASS | 208 conteúdos reconciliados pelas modalidades revisadas. |
| AC14 | PASS | 239 IDs acadêmicos e 63 critérios práticos preservados. |
| AC15 | PASS | Verificadas as pré-condições dos 13 IDs remanescentes. |
| AC16 | PASS | As quatro últimas pendências essenciais da F06.6 foram resolvidas. Os demais IDs dependem de etapas posteriores ou autorização específica. |
| AC17 | PASS | SHA-256 dos cinco snapshots e sete notebooks coincide com a linha-base. |
| AC18 | PASS | F06.7 permanece PENDING. |

### Demonstrações autorizadas

| ID | Evidência em `examples/academic/test_dados.py` |
| --- | --- |
| C-FUN-004 · DEC047 | `test_variacao_mensal_de_precos` apurou diferença de 0,50 e variação de 10% entre 5,00 e 5,50, conferida com frações em centavos. Base zero retornou variação relativa indisponível. |
| C-DAD-060 · DEC048 | `test_mascara_identificador_com_re_sub` mascarou o identificador fictício com `re.sub`. O separador adverso e o texto adjacente permaneceram literais. |
| C-OO-021 · DEC049 | `test_compreensao_de_localidades` normalizou quatro posições por list comprehension. Ordem, cardinalidade e entrada foram preservadas. Ausência e texto em branco produziram `None`. |
| C-PAC-010 · DEC050 | `test_chave_de_ambiente_ausente` confrontou `os.getenv` com `os.environ[]` em ambiente restaurado pelo teste. Conferiu `None`, padrão, `KeyError` com a chave esperada e o valor presente. |

### Testes e cobertura

Passaram os quatro testes direcionados e os **198 testes do projeto**. Na suíte acadêmica, **40 casos passaram nesta revisão**. Os dois casos Git restritos pelo sandbox e o caso de kernel separado mantiveram os três passes do ensaio autorizado anterior. O total é de **43 casos acadêmicos verificados**, sem repetir o ensaio do kernel. A cobertura combinada de produção foi **92,37830320%**, com 2.623/2.771 linhas e 698/824 ramificações. Ruff check, Ruff format --check, pre-commit e pip check passaram.

### Distribuição curricular e pendências

| Modalidade | Integral | Parcial | Sem evidência, incluindo adiados | Total |
| --- | ---: | ---: | ---: | ---: |
| A | 116 | 3 | 8 | 127 |
| B | 71 | 0 | 2 | 73 |
| C | 8 | 0 | 0 | 8 |
| **Total** | **195** | **3** | **10** | **208** |

Dos 17 IDs anteriormente pendentes, quatro foram verificados nesta remediação. As pré-condições dos 13 restantes foram revisadas. O ramo local continua sem commits. Nenhuma pendência essencial da F06.6 permanece aberta.

| ID | Situação | Fase ou autorização responsável | Evidência exigida |
| --- | --- | --- | --- |
| C-DAD-022 | ADIADO | Versionamento autorizado | Duas revisões com diff e mensagens. |
| C-DAD-023 | PARCIAL | F06.7 | Reexecutar o guia em instalação limpa da versão atual. |
| C-DAD-027 | ADIADO | F06.7, com autorização remota | Evidência de execução real do workflow. |
| C-QA-001 | ADIADO | Versionamento autorizado | Histórico distribuído com revisões. |
| C-QA-002 | ADIADO | F09 | URL e conteúdo da entrega publicada. |
| C-QA-005 | ADIADO | Versionamento autorizado | Revisões que permitam verificar fetch e pull. |
| C-QA-007 | PARCIAL | Versionamento autorizado | Histórico real além do status e diff já demonstrados. |
| C-QA-009 | ADIADO | Versionamento autorizado | Evidência de identidade e mensagem em revisão existente. |
| C-QA-010 | ADIADO | F09 | Referência publicada e push autorizado. |
| C-QA-024 | ADIADO | F06.7 | Hook externo com revisão fixa em ambiente de reprodução. |
| C-QA-039 | ADIADO | F07, com autorização remota | Bloqueio e correção via CI depois da disponibilização do workflow. |
| C-QA-040 | PARCIAL | F06.7 | Reproduzir a versão atual em ambiente limpo. |
| C-PRJ-001 | ADIADO | F06.7 | Reproduzir o estágio definitivo e restaurar com DVC. |

F08 auditará as evidências e a rastreabilidade. Nenhum dos 13 IDs depende exclusivamente dessa auditoria. A F06.7 aguarda autorização.
