# F07 · Garantia de qualidade e CI remota

**07/12/2026 · BLOCKED · 7 PASS, 0 FAIL, 9 NOT VERIFIED.** O proprietário aprovou a F06.7 com 16 PASS, encerrou a F06 e autorizou a F07. A baseline de entrada é `977a869`. [Decisões](../DECISIONS.md)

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
