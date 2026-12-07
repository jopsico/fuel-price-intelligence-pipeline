# F09.1 · Preparação da publicação

**07/12/2026 · preparação READY FOR REVIEW · sete critérios PASS.** O proprietário aprovou a F08 com oito critérios PASS e autorizou a preparação local da F09. Destino aprovado: `jopsico/fuel-price-intelligence-pipeline`. A liberação permanece condicionada à decisão sobre materiais históricos e à autorização da F09.2.

**Histórico da ocorrência.** Na leitura inicial, o GitHub retornou PUBLIC autenticado e HTTP 200 anônimo com `private=false`. O proprietário esclareceu que fez manualmente a mudança prematura por entender que a publicação já estava autorizada. O próprio proprietário restaurou PRIVATE. A leitura autenticada da revisão final confirmou PRIVATE e a consulta anônima retornou HTTP 404. A main segue em `db46645398a2997e460757fbcc4643eaadc3b627`. Os históricos, branches e evidências de CI foram preservados.

## Critérios e evidências

| Critério | Resultado | Evidência |
| --- | --- | --- |
| PR-01 · Governança | PASS | Aceite da F08, escopo da F09.1, destino, MIT para código próprio e prazo registrados. |
| PR-02 · Integração local | PASS | Cópia isolada `.bootstrap/f091-readiness` baseada na main saneada `db46645`, sem remoto configurado. Documentação selecionada aplicada localmente, mantendo o workflow, os artefatos DVC e os commits já verificados. |
| PR-03 · Apresentação bilíngue | PASS | `README.md` e `README.en.md` com navegação recíproca, arquitetura, produtos, fontes, metodologia, limitações e rotas equivalentes para fixtures e dados autorizados. |
| PR-04 · Licenciamento | PASS | `LICENSE` contém o texto MIT padronizado. `LICENSING.md` limita a concessão ao código próprio. Metadados instalados identificam `fpip 0.1.0` e `License-File: LICENSE`. O `pyproject.toml` permanece intacto, sem declaração genérica adicional de direitos. |
| PR-05 · Exposição e autorização | PASS | Contenção comprovada. O proprietário verificou a tela de inicialização e desabilitou a Wiki. A evidência de API fornecida confirma `has_wiki=false` e `private=true`. O inventário residual está separado para decisão de publicação. |
| PR-06 · Reprodução direcionada | PASS | Comandos bilíngues equivalentes. Instalação, CLI, pip check, reprodução sintética e recuperação verificadas em venv limpa Windows. F06.7 sustenta o trecho de reprodução integral autorizada de TA-048. |
| PR-07 · Entrega e currículo | PASS | Inventário e checklist preparados. Balanço de 206/208 e pendências acadêmicas preservados. |

## Inventário de exposição

- **Git.** A consulta anônima anunciou `main` em `db46645398a2997e460757fbcc4643eaadc3b627` e `qa/f07-regression` em `1548e67902893c7e11d242350c5bcf65740cb1e5`. Sem tags ou refs de PR anunciadas. As duas branches alcançam dez commits distintos, 160 pares nome/blob e 132 caminhos distintos. Todos os endereços de autoria e committer verificados correspondem ao noreply confirmado. A varredura dos blobs textuais alcançáveis não encontrou padrões de segredo ou caminhos pessoais. Os CNPJs formatados e a URL com credenciais pertencem a fixtures sintéticas, com domínio reservado no caso da URL. As árvores alcançáveis contêm ponteiros DVC e metadados, sem snapshots, arquivos de produtos reais, notebooks, logs versionados ou configuração DVC privada. Os checks cobrem o material alcançável e as superfícies consultadas.
- **GitHub Actions.** Sete runs listados, cinco concluídos com oito jobs cujos logs foram obtidos e dois na fila com zero jobs. A varredura dos logs não sinalizou segredo, e-mail ou CNPJ formatado. Os caminhos Windows sinalizados pertencem à conta do runner hospedado. Os logs expõem resumos de testes, diagnósticos e cobertura. A API retornou zero artefatos e zero deployments. Não foram encontrados PRs, releases, forks ou issues abertos. Discussões desabilitadas e Pages retornou 404. Na inspeção inicial a Wiki estava habilitada e a consulta anônima não retornou conteúdo verificável. A contenção posterior está registrada abaixo.
- **Documentação e DVC.** Relatórios e diagramas alcançáveis já descrevem contagens, desempenho, resumos analíticos e incidentes de CI. A branch de regressão deixa observável a fixture intencionalmente alterada no histórico. Nenhuma dessas superfícies foi removida. O manifesto registra nomes, origem e hashes. Os cinco ponteiros e o lock não concedem acesso ao armazenamento externo local. Os comandos preparados usam exemplos de caminho e configuração DVC local.
- **Contenção e Wiki.** A consulta Git anterior retornou `Repository not found` com a Wiki habilitada. Em seguida, o proprietário verificou a tela `Create the first page`, evidência de ausência de inicialização visível, e desabilitou a Wiki. A evidência independente de API fornecida pelo proprietário registra `has_wiki=false` e `private=true`. As verificações fornecidas foram reutilizadas sem nova auditoria da Wiki ou mudança de configuração.

## Arquivos preparados e classificação

| Grupo | Inventário local | Condição |
| --- | --- | --- |
| Apresentação e direitos | `README.md`, `README.en.md`, `LICENSE`, `LICENSING.md` | Candidatos de publicação, sujeitos à liberação do proprietário. O conteúdo MIT não se estende às dependências, fontes de dados, derivados reais ou materiais do professor. |
| Governança | `docs/DECISIONS.md`, `docs/PROJECT_STATUS.md`, `docs/ROADMAP.md`, `docs/quality/F09_1_PUBLICATION_READINESS_REPORT.md` | Preparados para revisão local. Governança e histórico operacional devem passar pelo filtro da versão pública. |
| Evidências e rastreabilidade | Checklist, matriz curricular, plano acadêmico, critérios e matriz de requisitos, relatórios F07, F08 e reconciliação de aceite F07 | Preparados na cópia isolada para revisão seletiva. Conservar integralmente a evidência local e separar links a materiais privados ou resumos quantitativos ainda em revisão. |
| Baseline técnica | `src/`, `tests/`, `examples/`, `scripts/`, CI, pacote e metadados DVC controlados | Sem diferenças Git em relação a `db46645`. Referências Git e CI originais permanecem disponíveis como evidência. |

## Resultados agregados propostos

O proprietário autorizou a preparação dos resumos nacionais abaixo, condicionada à revisão de direitos, granularidade e contexto. Os READMEs candidatos apresentam os valores no recorte janeiro/2025–junho/2026, com os denominadores ANP e da amostra de pareamento, a unidade de cada contagem e a indicação do ambiente de benchmark. São contagens e medidas globais, sem microdados, identificadores, recortes territoriais ou registros de uma linha. A entrega pública continua condicionada à autorização final do proprietário. As permissões de redistribuição dos datasets e derivados reais permanecem as registradas na F08.

| Grupo | Conteúdo proposto para revisão | Condição |
| --- | --- | --- |
| Alcance e volume | 1.241.732 entradas no total. ANP 1.236.143, IBGE 5.571, BCB 18. DP-01 1.227.029, DP-02 86.304, DP-03 319.450, DP-04 14.458 e DP-05 56.442. | Citar período, universos e relatório validado. Só publicar o resumo autorizado. |
| Rejeições e qualidade | 9.114 sem conteúdo de 1.236.143 entradas ANP e 22.139 sinais IQR no universo integrado. | Os sinais são alertas, preservados na amostra. |
| Comparação de combustíveis | 268.098 pares completos com 536.196 observações e 58.794 sem contraparte sobre 594.990 candidatas. | As razões comparam preços de etanol e gasolina comum. |
| Desempenho e qualidade de engenharia | 267,105 s e 263,640 s, até 3,14 GiB no ambiente medido. 92,38% combinados e resultados de Windows/Linux da F07. | Indicar ambiente, limites e revisão da execução. Sem compartilhar logs locais. |
| Linha a linha ou recortes identificáveis | CSV, JSON, Parquet e métricas reais exportáveis, notebooks e logs sensíveis. | Fora da entrega. Preferir fixtures sintéticas e referências oficiais. |

[Relatório de carga e desempenho](../implementation/F06_5_LOAD_END_TO_END_REPORT.md) · [Produtos analíticos](../implementation/F06_4_ANALYTICAL_PRODUCTS_REPORT.md) · [Auditoria das fontes](F08_FINAL_AUDIT_REPORT.md#fontes-oficiais-e-atribuição)

### Resultados históricos fora da autorização atual

| Arquivo ou superfície | Granularidade residual | Risco e recomendação |
| --- | --- | --- |
| `docs/implementation/F06_3_DATA_INTEGRATION_REPORT.md` e `F06_4_ANALYTICAL_PRODUCTS_REPORT.md` | Ceará e Nordeste, municípios e estabelecimentos. Estatísticas mensais de gasolina do Ceará, razões, suporte e órfãs de Fortaleza e Ceará. | Recortes geográficos e temporais, alguns com grupos pequenos. Manter em revisão privada salvo autorização específica. |
| `docs/discovery/F02_3_DATA_PROFILING_REPORT.md`, `F02_4_INTEGRATION_FEASIBILITY_REPORT.md`, `DATA_QUALITY_INVENTORY.md` e `docs/implementation/F06_2_VALIDATION_NORMALIZATION_REPORT.md` | Perfis por semestre, UF, produto e combinações regionais. Deficiências, exceções e vínculos do cadastro, fatores mensais e referências de ponderação. | Combinações podem expor recortes e gerar interpretações fora de contexto. Limitar a versão pública à metodologia e aos resumos já selecionados. |
| `docs/implementation/F06_4_ANALYTICAL_PRODUCTS_REPORT.md`, `F06_5_LOAD_END_TO_END_REPORT.md`, `F06_7_REPRODUCIBILITY_ENGINEERING_REPORT.md` e `docs/requirements/ACCEPTANCE_CRITERIA.md` | Contagens estratificadas de DP-02/03/04 por território, bandeira ou suporte, detalhes de arquivos, versões e hashes além dos resumos nacionais. | Granularidade e metadados excedem a seleção. Revisar separadamente o que pode ser exposto para fins de reprodutibilidade. |
| `qa/f07-regression`, runs GitHub Actions e `docs/quality/F07_QUALITY_ASSURANCE_REPORT.md` | Fixture alterada no ensaio, logs completos, diagnósticos, avisos e histórico operacional. | Possibilidade de confundir a regressão deliberada com a entrega. Preservar as evidências e exigir decisão sobre a visibilidade dessas superfícies. |

Esses materiais permanecem em commits alcançáveis. Retirar conteúdo da árvore final deixaria os blobs no histórico. Se o proprietário optar por excluir material alcançável da futura superfície pública, manter PRIVATE até decidir entre autorizar a exposição desse histórico ou preparar uma exportação pública separada, com novo destino sujeito à aprovação. Nenhum histórico, branch ou run foi removido.

## Reprodução, integração e F09.2

A revisão verificou o roteiro compartilhado dos READMEs em venv Windows nova com Python 3.13.2, a partir da cópia candidata. Executou a instalação editável com as restrições e pytest 9.2.0, apenas com wheels locais já disponíveis. `pip check` passou, a CLI retornou `fpip 0.1.0` e exibiu a ajuda de `run`. O teste sintético dos cinco produtos passou em 3,38 s, reabrindo os artefatos e verificando hash, contagens e repetição. O roteiro Linux ainda usa a evidência de instalação e suíte sintética da F07, que instalou o wheel em CI.

**TA-048 · EVIDENCIADO.** Os READMEs descrevem as mesmas etapas e deixam explícitos os limites dos caminhos sintético e integral. A F06.7 comprova o trecho autorizado do guia: DVC pull dos cinco ponteiros em clone sem cache, SHA-256 dos cinco snapshots, `dvc repro --force --no-run-cache reproduce` e comparação lógica dos cinco produtos. A instalação, CLI e execução sintética em venv limpa foram verificadas na etapa anterior. Nesta revisão, `python -m pytest -q -s docs/quality/ta048_recovery_probe.py` passou em 2,71 s, em nova venv Python 3.13.2 e área temporária isolada. A CLI saiu com **0 → 1 → 0**. A troca de um byte no snapshot sintético produziu divergência de SHA-256 conferida contra o manifesto, `IntegrityError` na extração e evento JSONL de falha. O ponteiro anterior ficou idêntico e a reabertura verificou os cinco produtos. Restaurar os bytes originais permitiu publicar nova versão com manifesto e hashes válidos, vinculada à anterior. O ensaio inicial foi ajustado para decodificar a saída Windows em UTF-8 e distinguir o diagnóstico da CLI da comprovação independente do hash. A produção não foi alterada.

A referência candidata é o checkout local `.bootstrap/f091-readiness` em `db46645` com 17 arquivos preparados no diretório de trabalho, incluindo o ensaio de recuperação. O candidato permanece sem commit novo e sem remoto de envio. O histórico original local e a main remota permanecem independentes.

1. **Fechar o inventário público.** Com PRIVATE e Wiki desabilitada comprovados, obter decisão do proprietário sobre o material já alcançável fora da autorização e autorização formal da F09.2.
2. **Integrar a seleção.** Partir do SHA confirmado da main saneada. Comparar os deltas documentais, revisar cada arquivo para público e criar posteriormente um commit normal com autoria noreply em branch derivada daquela main. Usar a revisão autorizada e avanço normal ou PR, preservando o histórico remoto. O original local fica independente. Nenhum force push.
3. **Conferir a referência de entrega.** Revisar README, licença, links, seleção de resumos e exclusões. Associar a evidência de TA-048 à referência final, repetindo somente verificações afetadas por diferenças materiais.
4. **Publicar e validar.** Somente após autorização formal, conferir acesso anônimo ao destino final, URL, commit, README, licença e exclusões. Registrar C-QA-002, C-QA-010 e a parte final de TA-027 pela referência aprovada.
5. **Submeter.** O proprietário confirma autoria individual e envia a URL final pelo ambiente virtual até **10/12/2026**. Conferir o conteúdo submetido e arquivar comprovante datado para TA-029 e REQ-014/015/017.

**Balanço.** 208 conteúdos, 206 integrais e dois adiados, A 127/B 73/C 8, 239 IDs. Dos 63 TAs, 60 evidenciados, dois parciais (TA-027, TA-029) e um condicional (TA-031). C-QA-002 e C-QA-010 permanecem pendentes.
