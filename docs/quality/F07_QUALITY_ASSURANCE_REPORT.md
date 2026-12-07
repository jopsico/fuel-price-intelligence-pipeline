# F07 · Garantia de qualidade e CI remota

**Histórico da primeira verificação · 07/12/2026 · BLOCKED · 7 PASS, 0 FAIL, 9 NOT VERIFIED.** O proprietário aprovou a F06.7 com 16 PASS, encerrou a F06 e autorizou a F07. A baseline de entrada é `977a869`. A avaliação corrente está ao fim deste relatório. [Decisões](../DECISIONS.md)

O GitHub confirmou o repositório `jopsico/fuel-price-intelligence-pipeline` como **PRIVATE** e vazio. O remoto `github` está configurado separadamente de `fpip-local`. O push, os IDs e links de runs, a main remota e a branch remota de regressão aguardam saneamento e verificação da franquia. [Repositório privado](https://github.com/jopsico/fuel-price-intelligence-pipeline)

## Critérios da fase

| ID | Resultado | Evidência ou condição |
| --- | --- | --- |
| AC01 | PASS | Aceite formal registrado em 07/12/2026, com baseline e medidas aprovadas. |
| AC02 | PASS | Três commits da baseline, 130 caminhos e 146 pares caminho/blob revisados. Endereço Git pessoal de visibilidade externa não confirmada bloqueou o envio. |
| AC03 | PASS | Conta autenticada `jopsico`, propriedade e visibilidade PRIVATE confirmadas no GitHub. |
| AC04 | NOT VERIFIED | Push suspenso antes da transferência. |
| AC05 | NOT VERIFIED | Resolução das dependências em runner Linux depende da CI. |
| AC06 | NOT VERIFIED | Workflow preparado para build, instalação de wheel, importação, CLI e pip check fora da árvore. Falta execução remota. |
| AC07 | NOT VERIFIED | Sem run remoto. |
| AC08 | NOT VERIFIED | Lint, formatação e testes têm evidência Windows da F06.7. Falta evidência da CI. |
| AC09 | NOT VERIFIED | Baseline Windows de 92,37830320% e limiar conferido localmente. Falta medida no runner remoto. |
| AC10 | NOT VERIFIED | Mutação controlada detectada localmente pela asserção esperada. Falta run remoto com falha. |
| AC11 | NOT VERIFIED | Fixture corrigida passou localmente. Falta run remoto com sucesso. |
| AC12 | NOT VERIFIED | A main local preserva os contratos e a produção. Falta sincronização e CI verde na main remota. |
| AC13 | PASS | Cada um dos 63 critérios TA reconciliado com evidência ou lacuna explícita. |
| AC14 | PASS | Rastreabilidade atualizada, com os dois IDs da CI ainda adiados em F07. Preservados 208 conteúdos e 239 IDs. |
| AC15 | PASS | Código de produção preservado. A mesma fixture executada via CLI em duas raízes Windows com espaços produziu cinco produtos equivalentes. |
| AC16 | PASS | Repositório privado vazio. Nenhum código, dataset ou cache transferido. Nenhuma execução Actions ou publicação pública iniciada. |

## Privacidade, custo e proposta de saneamento

A auditoria percorreu as árvores dos três commits alcançáveis de `977a869`, os conteúdos distintos e os campos de autor e committer. As sentinelas de segredo e identificador encontradas nos testes correspondem a fixtures. Os cinco ponteiros DVC, o lock e o manifesto contêm caminhos relativos, hashes, tamanhos e metadados de integridade. O histórico analisado exclui snapshots, derivados reais, notebooks originais, logs, caches e configuração privada de Git e DVC. Sete caminhos fictícios incluindo segredo, dado bruto e notebook foram rejeitados pelo inventário Git.

Os três commits contêm o mesmo endereço pessoal de autoria e committer. Ele difere do endereço público fornecido pela API para a conta autenticada e não usa o domínio `users.noreply.github.com`. A sessão autenticada não permite confirmar a visibilidade desse endereço no cadastro de e-mails. O relatório omite o valor. O push foi suspenso diante da falta de autorização para transferir esse metadado.

**Proposta para o proprietário.** Autorizar uma cópia Git isolada para envio, com endereço `noreply` confirmado pelo proprietário em autor e committer. Preservar conteúdo, ordem e mensagens das revisões, verificar a equivalência das árvores e auditar todos os novos objetos alcançáveis. Os novos commits terão SHAs próprios. A main e o bare locais preservam o histórico original. A cópia saneada pode então ser usada para o primeiro push normal ao GitHub privado.

O GitHub oferece uso incluído para runners padrão de repositórios privados. A consulta autenticada de uso retornou HTTP 404 e informou falta do escopo `user`. O saldo da conta e o bloqueio de excedentes permanecem sem confirmação. Antes de acionar Actions, conferir a franquia restante e o controle de gastos na conta. A configuração preparada usa runners padrão, 15 minutos por job e dispensa cache persistente ou upload de artefatos. [Franquia por plano](https://docs.github.com/en/billing/reference/product-usage-included)

## CI, regressão e qualidade

- O YAML revisado mantém os SHAs das Actions, runners Windows e Linux e cobertura combinada com limite de 90%. Constrói e instala o wheel com dependências diretas fixadas. Aplica as restrições transitivas Windows somente no Windows. O pacote e seu recurso JSON são verificados fora do checkout. Ruff, pytest de projeto e `pytest examples/academic` usam código e fixtures sintéticas. A estrutura do YAML foi validada localmente. [Workflow](../../.github/workflows/ci.yml)
- A simulação local de C-QA-039 alterou somente uma cópia privada de `test_variacao_mensal_de_precos`. A entrada de janeiro mudou de 5,00 para 4,90 com oráculo intacto. Pytest registrou uma falha de asserção. Após restaurar 5,00, um teste passou. A futura branch isolada deve reproduzir as duas revisões e preservar seus SHAs e links de runs, com o hook local omitido somente nesse ensaio. O teste real da main permanece intacto.
- A baseline Windows aprovada mantém 198 testes, 43 casos acadêmicos e cobertura agregada de 92,37830320%. Como complemento, a F07 confirmou rejeição e correção por Ruff, o limiar em fixture de 100 linhas (89 falha, 90 passa) e a equivalência de DP-01 a DP-05 em duas raízes distintas com espaços. A F07 reutilizou a evidência de ETL real e restauração DVC da F06.7. [Baseline](../implementation/F06_7_REPRODUCIBILITY_ENGINEERING_REPORT.md)
- **63 critérios práticos reconciliados.** 55 evidenciados, sete parciais e um condicional. [Evidência por critério](F07_ACCEPTANCE_RECONCILIATION.md)

## Currículo e bloqueios

**208 conteúdos · A 127 · B 73 · C 8 · 204 integrais · zero parciais · quatro adiados.** A classificação de 206 integrais depende das duas evidências remotas. [Matriz curricular](../TRACEABILITY_MATRIX.md)

| ID | Fase | Evidência remanescente |
| --- | --- | --- |
| C-DAD-027 | F07 | Run GitHub Actions concluído com lint e testes, ID ou URL e logs. |
| C-QA-039 | F07 | Runs encadeados da branch de regressão, com reprovação esperada e correção aprovada. |
| C-QA-002 | F09 | URL e conteúdo da entrega publicada após autorização. |
| C-QA-010 | F09 | Referência final publicada após push autorizado. |

O saneamento do histórico e a confirmação da franquia são os bloqueios antes do push e da CI. Execução remota, compatibilidade Linux e CI verde da main permanecem NOT VERIFIED. A F07 aguarda resolução desses bloqueios.

## Retomada · 07/12/2026

O proprietário autorizou a cópia isolada com identidade `noreply` e confirmou pelas capturas de tela da conta `jopsico` a proteção de e-mail, US$ 18 de computação incluída e 2 GB de armazenamento incluído, sem consumo. O orçamento adicional de Actions é US$ 0,00 com bloqueio de excedentes ativo. Os US$ 0,05 registrados em Free usage foram integralmente descontados. Esta é evidência manual fornecida pelo proprietário. Nenhuma configuração financeira foi alterada.

| Commit original | Commit saneado | Árvores |
| --- | --- | --- |
| `1a157b9c3dd204f76b77d13667c1a37255a8910c` | `7444b115b3fb3178e1a0ca9b0a7b607dcaa4bca1` | Idênticas |
| `02302989bfc63b206b80c8de2df39b1229d1910d` | `ca9dd311a8e6983b3e8f41b8a3098684beafecb4` | Idênticas |
| `977a869857835bd16e5d82e185a6c0872c5832ec` | `5f411715043feaad9dfd252735945eb04577ea01` | Idênticas |
| `8c5683485881c52dc4e1525e64d8cf879a36120e` | `0cdc3c0a44cfef09c3536f6ba5b9e5c0d10b06a1` | Idênticas |

Foram preservados nomes de autoria e committer, datas com seus fusos, mensagens, ordem e relações de parentesco. A identidade `noreply` foi configurada apenas na cópia. A auditoria confirmou a ausência do endereço privado nos commits saneados, equivalência dos arquivos já revisados e restrição do primeiro envio a `refs/heads/main`. O repositório original, o bare privado, os snapshots e o DVC foram preservados.

O GitHub reconfirmou a conta, o repositório vazio e a visibilidade PRIVATE. A primeira tentativa de push foi rejeitada pela falta do escopo OAuth `workflow` no GitHub CLI. Foi iniciada a renovação para obter esse escopo. A aceitação da referência remota e a CI permanecem pendentes enquanto a autorização OAuth não for concluída.

A branch local `qa/f07-regression` da cópia isolada contém `9d5becb`, que altera somente a entrada sintética de janeiro na fixture acadêmica já verificada. O commit preserva o oráculo e ficou fora da main. O push dessa branch aguarda a execução bem-sucedida da baseline saneada.

A renovação OAuth com escopo `workflow` foi concluída e o GitHub aceitou a main saneada. O primeiro run passou no Windows. No Linux, `ubuntu-latest` apontava para Ubuntu 26.04 e a configuração do Python 3.13.2 falhou antes do build. A correção `56b1c20` fixou Ubuntu 24.04, para o qual o catálogo oficial da Action fornece o build x64 de Python 3.13.2. A main mantém o job Windows. Na branch de regressão, a matriz usa somente Linux para evitar jobs redundantes. A fixture foi reaplicada sobre a base corrigida em `72e63e5`. [Primeira execução](https://github.com/jopsico/fuel-price-intelligence-pipeline/actions/runs/47893324988) · [Execução com Ubuntu fixado](https://github.com/jopsico/fuel-price-intelligence-pipeline/actions/runs/47897020124)

A main `56b1c20` passou com Python 3.13.2 nos dois runners. Os jobs resolveram as dependências, construíram sdist e wheel, instalaram o wheel, conferiram importação e CLI fora da árvore e aprovaram pip check, Ruff lint e Ruff format. O Windows teve 198 testes de projeto e 43 acadêmicos aprovados. O Linux teve 197 testes de projeto aprovados, um caso exclusivo de Windows ignorado e 43 acadêmicos aprovados. Ambos registraram **92,38%** de cobertura combinada de linhas e ramificações, acima dos 90% exigidos. [Jobs e logs da main](https://github.com/jopsico/fuel-price-intelligence-pipeline/actions/runs/47897020124)

O run de regressão em `72e63e5` falhou exclusivamente na asserção esperada da fixture acadêmica. A entrada fictícia alterada produziu `Decimal('0.60')` para o esperado `Decimal('0.50')`. O job registrou um teste acadêmico reprovado e 42 aprovados. A correção `90db637` restaurou a fixture. O GitHub aceitou o push, mas não apresentou um run de Actions para esse SHA na verificação. O commit seguinte, `df53a1e`, acrescentou somente um comentário que explica o oráculo independente na fixture restaurada, e foi enviado na mesma branch para obter evidência da correção. [Falha esperada](https://github.com/jopsico/fuel-price-intelligence-pipeline/actions/runs/47899001731)

Como os dois pushes corretivos não geraram runs de Actions, `db46645` habilitou `workflow_dispatch` e desativou disparos automáticos por push somente para a branch `qa/f07-regression`. A configuração foi aplicada à branch em `1548e67`, com o oráculo e a fixture restaurados. Foi solicitado um único run manual no Linux mantendo todas as verificações. Como o GitHub tampouco criou um run automático para `db46645`, foi solicitado um único run manual da main final nos dois runners. [Run manual da correção](https://github.com/jopsico/fuel-price-intelligence-pipeline/actions/runs/47899970062) · [Run da main final](https://github.com/jopsico/fuel-price-intelligence-pipeline/actions/runs/47900151062)

## Avaliação final dos 16 critérios

| ID | Resultado | Evidência |
| --- | --- | --- |
| AC01 | PASS | Aceite formal da F06.7 registrado. |
| AC02 | PASS | Quatro árvores equivalentes, histórico e metadados saneados e auditados. |
| AC03 | PASS | Propriedade e visibilidade PRIVATE confirmadas. |
| AC04 | PASS | Push normal do histórico saneado, sem snapshots nem cache DVC. |
| AC05 | PASS | Python 3.13.2 e dependências resolvidos no Ubuntu 24.04. |
| AC06 | PASS | Sdist e wheel construídos e wheel instalado. CLI, importação e pip check passaram. |
| AC07 | PASS | CI regular da main `56b1c20` concluída com sucesso nos dois runners. |
| AC08 | PASS | Ruff, suíte do projeto e suíte acadêmica passaram em Windows e Linux. |
| AC09 | PASS | 92,38% de cobertura combinada em ambos os runners, acima do limiar de 90%. |
| AC10 | PASS | Linux detectou a mutação esperada na fixture, com falha de asserção e código 1. |
| AC11 | PASS | Correção `1548e67` aprovada no Linux com 43 casos acadêmicos. [Run 47916101508](https://github.com/jopsico/fuel-price-intelligence-pipeline/actions/runs/47916101508) |
| AC12 | PASS | Main final `db46645` íntegra, com CI bem-sucedida em Windows e Ubuntu 24.04. [Run 47916572563](https://github.com/jopsico/fuel-price-intelligence-pipeline/actions/runs/47916572563) |
| AC13 | PASS | 63 critérios reconciliados. [Evidências por ID](F07_ACCEPTANCE_RECONCILIATION.md) |
| AC14 | PASS | C-DAD-027 e C-QA-039 integrais após conferência da main, da falha esperada e da correção remota. |
| AC15 | PASS | Produção preservada e comportamento Windows/Linux comprovado. |
| AC16 | PASS | Repositório privado, uso de runners padrão dentro dos controles da franquia confirmada e sem upload de artefatos, dados ou publicação pública. |

**16 PASS, 0 FAIL, 0 NOT VERIFIED · READY FOR REVIEW.** Local original `8c56834`, cópia saneada equivalente `0cdc3c0`, main privada final `db46645`. A F07 aguarda o aceite formal do proprietário.

**208 conteúdos.** A 127, B 73 e C 8. 206 integrais, zero parciais e dois adiados. C-QA-002 e C-QA-010 seguem para a F09. Os 63 critérios práticos têm 59 evidenciados, três parciais e um condicional.

### Histórico da fila e substituições

Os runs `47899970062` e `47900151062` permaneceram na fila com zero jobs atribuídos. A tentativa de cancelamento forçado devolveu HTTP 409 nos dois casos, com a mensagem `Cannot cancel a workflow run that has not been queued yet.` A verificação final substituiu essas referências por runs concluídos com sucesso nos mesmos SHAs completos e branches, respectivamente `47916101508` em `qa/f07-regression` e `47916572563` em `main`. As referências originais permanecem no histórico operacional.

### Resultados definitivos e avisos

| Run | Runner | Projeto | Acadêmicos | Cobertura |
| --- | --- | --- | --- | --- |
| 47916101508 · correção | Ubuntu 24.04 | 197 aprovados, um ignorado | 43 aprovados | 92,38% |
| 47916572563 · main | Ubuntu 24.04 | 197 aprovados, um ignorado | 43 aprovados | 92,38% |
| 47916572563 · main | Windows | 198 aprovados | 43 aprovados, um aviso | 92,38% |

O único aviso contado pelo pytest no Windows foi um `RuntimeWarning` de pyzmq em `zmq/_future.py:718`. O loop Proactor não implementa `add_reader` e o pyzmq registrou uma thread seletora via Tornado. É um aviso de compatibilidade do ambiente e o teste acadêmico passou. Os logs também registram avisos de depreciação da infraestrutura JavaScript, com Actions declaradas para Node.js 20 executadas em Node.js 24 e menção a `punycode`. Esses avisos são distintos do aviso contado pelo pytest e os jobs terminaram com sucesso. [Job Windows](https://github.com/jopsico/fuel-price-intelligence-pipeline/actions/runs/47916572563/job/146967989036)
