# FPIP · Reconciliação da auditoria independente da F02.0

**04/12/2026 · READY FOR REVIEW.** O parecer independente foi favorável após ajustes pontuais. A reconciliação corrigiu a classificação de obrigatoriedade, ampliou os critérios de evidência e as referências acadêmicas, protegeu dados locais adicionais e confirmou as instalações Python. O aceite formal permanece com o proprietário.

## Constatações e contagens

A auditoria confirmou que os sete originais correspondem aos SHA-256 do relatório de abertura. Confirmou também a fidelidade geral ao enunciado, a ausência de IDs duplicados ou ausentes e a correspondência entre as referências acadêmicas e as células dos notebooks. A reconciliação repetiu essas verificações localmente.

| Medida | Antes | Depois |
|---|---:|---:|
| Notebooks com SHA-256 coincidente | 7 | 7 |
| Células Markdown, código e raw | 143 / 151 / 5 | 143 / 151 / 5 |
| Células totais, saídas e células vazias | 299 / 71 / 32 | 299 / 71 / 32 |
| Profundidade curricular, desenvolvidos / exercitados / mencionados | 114 / 41 / 53 | 114 / 41 / 53 |
| IDs curriculares | 208 | 208 |
| Requisitos oficiais | 17 | 17 |
| IDs na matriz, todos PENDING | 239 | 239 |
| IDs únicos no registro de decisões | 14 | 17 |

O enunciado conserva o mínimo de 10.000 linhas na extração, o prazo de 10/12/2026 e a rubrica 4/4/2. O relatório de abertura permanece como registro histórico local, com SHA-256 `6371A8952F343AFABE82AD2C8CAA6F6C9D6058BC6B8E42241D8D028FB6C21BFB`. A revisão preservou os sete notebooks e os 239 IDs da matriz.

## Correções e IDs afetados

As mudanças sincronizadas atingiram 78 linhas curriculares na checklist e na matriz. Os grupos abaixo se sobrepõem. Cada conjunto de cenários de verificação permanece subordinado ao ID curricular já existente.

| Correção | IDs e tratamento |
|---|---|
| Fundamentos de Python | C-FUN-001–C-FUN-011 têm obrigatoriedade explícita. C-FUN-009 já era obrigatório. A profundidade original de cada item foi mantida. |
| ETL, CI e tipos de teste | C-DAD-001 foi ligado a REQ-010–REQ-013. C-DAD-027 tem cobertura obrigatória e execução real do workflow como critério proposto. C-QA-031–C-QA-033 registram obrigatoriedade por DEC003 e DEC007. |
| Demais menções | C-DAD-002–007, C-DAD-009–026, C-DAD-044, 049, 054 e 063, C-MOD-003 e 015, C-PAC-006, C-QA-013–017 e C-QA-024 passaram a ter cobertura obrigatória por DEC003. A forma de demonstrar alternativas e conceitos brevemente citados ainda depende de DEC015. Ao todo, 52 linhas tiveram a classificação ajustada. |
| DVC, pre-commit e testes | C-PRJ-001 preserva profundidade “Mencionado” e obrigatoriedade por DEC007. OPT-01 e OPT-02 continuam opcionais para o professor e obrigatórios no FPIP. OWN-03 mantém testes automatizados como exigência do proprietário. |
| Critérios de execução propostos | 42 IDs receberam verificações observáveis: C-FUN-001–011, C-DAD-001, 027, 057–061 e 064, C-OO-027–031, C-MOD-008, 010, 011, 013–015, 017, 022 e 029, C-QA-022, 025–027, 031–033 e 038 e C-PRJ-001. Incluem cache ausente/acerto/limpeza/composição, retry, janela do limitador, limite de espera versus cancelamento, níveis de log, regex, qualidade dos dados, bloqueios de hook e recuperação e reprodução com DVC. |
| Referências complementares | C-OO-029 acrescenta MOD 12/18/28, C-OO-030 acrescenta MOD 11/18/26 e C-OO-031 acrescenta MOD 10/18/26/29. C-OO-028 acrescenta MOD 14/18. C-MOD-008 recebe exemplos PAC da guarda `__main__`. C-MOD-015/017/022/029 recebem células MOD de composição, interface pública, limites de wrappers e consumo de pacote em outro diretório ou notebook. C-DAD-001/027 e C-QA-033 recebem referências complementares. TST 17 sustenta CI em geral e A02 2 cita GitHub Actions. |

DEC015 mantém três modalidades propostas: aplicação no pipeline, demonstração acadêmica executável e fundamentação técnica. DEC016 propõe o registro de execução para comportamentos verificáveis. Os critérios listados são futuros. Nenhum conteúdo mudou de status de implementação.

## Arquivos afetados

- `docs/COURSE_CHECKLIST.md` e `docs/TRACEABILITY_MATRIX.md` foram atualizados em conjunto.
- `docs/ACADEMIC_REQUIREMENTS.md` registra a relação entre exigências do professor e do proprietário.
- `docs/DECISIONS.md` registra DEC015–DEC017 e as recomendações anteriores pendentes.
- `docs/ENVIRONMENT.md` registra a investigação do Python com caminhos anonimizados.
- `docs/PROJECT_STATUS.md` e `README.md` apontam para esta reconciliação.
- `.gitignore` protege dados analíticos, amostras locais e o relatório histórico.
- `docs/discovery/F02_0_REVIEW_RECONCILIATION.md` foi criado.

## Regras de exclusão e privacidade

A auditoria independente usou Git nativo em repositório temporário e detectou duas lacunas. Nesta revisão, o leitor de regras `ignore-walk` já distribuído com npm avaliou **35 caminhos hipotéticos em memória**. Os **19 excluídos** e os **16 admitidos** coincidiram com o esperado. O comando `rg --files --hidden --ignore-file .gitignore --no-ignore-parent` confirmou a exclusão dos sete notebooks e do relatório histórico nos arquivos reais.

| Cenário | Resultado nesta revisão |
|---|---|
| `data/analytics/out.parquet`, `reports/discovery/raw_sample.csv` e conteúdo em `reports/discovery/**/local_samples/` | Excluídos. A convenção para amostras adicionais é usar `raw_sample.*` ou o diretório `local_samples/`. |
| Notebooks, registros locais, arquivos de ambiente, cache DVC, dados brutos, intermediários e processados | Excluídos. |
| `dvc.yaml`, `dvc.lock`, `.dvc/config`, metadados `.dvc` junto a dados, `.env.example` | Admitidos. O teste avalia caminhos. O conteúdo de `.dvc/config` e de outros metadados exige revisão antes de eventual publicação. |
| `reports/discovery/summary.md`, `reports/discovery/2025/aggregated.csv`, `tests/fixtures/raw_sample.csv` e fixtures Parquet de teste | Admitidos. |

A reconciliação manteve o relatório histórico intacto e adicionou sua exclusão nominal pelo identificador local que contém. As referências públicas do README e do status apontam para este relatório. A inspeção dos Markdown fora de `references/academic/` localizou o caminho com nome de usuário apenas no relatório histórico. A documentação de ambiente usa caminhos relativos ou `%LOCALAPPDATA%`. A revisão de toda a árvore efetivamente selecionada para publicação fica para a etapa autorizada conforme a proposta DEC017.

## Investigação complementar do Python

`Get-Command` e `where.exe` não resolveram os comandos Python na sessão padrão. A leitura dos três escopos do PATH encontrou pastas do launcher, do gerenciador Python e de WindowsApps no processo, com restrições de acesso aos executáveis no perfil. As sondagens de registro e de locais usuais foram de leitura. Não havia configurações locais de interpretador em `.vscode/settings.json`, `.vscode/launch.json` ou arquivo `.code-workspace` na raiz. O interpretador do terminal integrado e o ambiente usado pelo CareerLens permanecem NOT VERIFIED.

Com acesso autorizado aos caminhos exatos, `py.exe -0p` localizou **Python 3.15.2, 3.14.0 e 3.13.2**, com 3.15 selecionado como padrão do launcher. A versão de patch e `sys.executable` vieram da execução por caminho absoluto de cada runtime. O pip respondeu nas três instalações, respectivamente em versões **26.2.2, 26.2.2 e 24.3.1**. Os caminhos anonimizados e comandos estão no [registro do ambiente](../ENVIRONMENT.md).

## Decisões pendentes

| Decisão | Ponto em aberto |
|---|---|
| DEC008 | Persistência em CSV, JSON e Parquet. |
| DEC009 | Aprovação técnica de ANP, IBGE e BCB após validação operacional. |
| DEC010 | Custo financeiro zero como restrição. |
| DEC011 | Abrangência nacional com foco no Ceará e no Nordeste. |
| DEC012 | Recorte de janeiro de 2025 a junho de 2026. |
| DEC014 | README em inglês e português e documentação interna em português. |
| DEC015 | Modalidades e alocação de demonstrações curriculares. |
| DEC016 | Critérios de evidência real de execução. |
| DEC017 | Anonimização e revisão prévia à publicação. |

## Matriz de verificação

| Verificação | Resultado | Evidência ou limitação |
|---|---|---|
| Integridade dos sete notebooks e do relatório histórico | PASS | Comparação SHA-256 com a abertura e com o início da reconciliação. |
| Contagens do material e profundidade curricular | PASS | Parser JSON confirmou 299 células, 71 saídas, 32 vazias e a distribuição de tipos. As 208 classificações de profundidade foram comparadas com a versão anterior. |
| IDs, contagens e status da matriz | PASS | 239 IDs únicos, nenhuma ausência, 17 requisitos oficiais e todos os itens PENDING. |
| Sincronização dos campos curriculares e referências | PASS | Comparação de nome, fonte, obrigatoriedade, aplicação, evidência e status. 408 referências consultadas na checklist e no enunciado apontam para células existentes, não vazias e do tipo correto. |
| Cobertura obrigatória e critérios de evidência | PASS | 52 classificações corrigidas e 42 conjuntos de critérios propostos. Verificação documental nesta fase. |
| Decisões e privacidade documental | PASS | Estados da baseline preservados, três propostas novas, caminhos locais anonimizados e arquivo histórico excluído nominalmente. |
| Regras de exclusão nos casos avaliados | PASS | 35 casos hipotéticos e listagem real com os filtros de exclusão. |
| Git nativo após a mudança | NOT VERIFIED | A auditoria verificou a versão anterior com Git nativo. A reconciliação usou verificações em memória e ripgrep, mantendo a restrição de inicialização. |
| Python instalado e pip | PASS | Launcher, versão e executável de três runtimes confirmados. pip respondeu com código 0 nas três execuções. |
| Interpretador do terminal integrado | NOT VERIFIED | Workspace sem seleção local de interpretador. A sessão do terminal integrado e a configuração de CareerLens ficaram fora da inspeção. |
| Escopo e estado | PASS | Workspace sem `.git` ou `.dvc`. Alterações limitadas a documentos e regras de exclusão. F02.1 segue PENDING. |

**Total da reconciliação: 9 PASS, 0 FAIL, 2 NOT VERIFIED.** Os pontos não verificados são a execução das regras novas com Git nativo e a seleção do Python no terminal integrado. A documentação reconciliada está **READY FOR REVIEW**. A aprovação formal e a autorização de F02.1 aguardam manifestação do proprietário.
