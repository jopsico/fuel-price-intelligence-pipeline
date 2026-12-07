# FPIP · Relatório consolidado de descoberta

**04/12/2026 · READY FOR REVIEW · 10 PASS, 0 FAIL, 0 NOT VERIFIED.** O FPIP dispõe de volume, chaves e referências suficientes para estudar os preços de revenda de janeiro de 2025 a junho de 2026. Os testes preservaram 1.227.029 observações em ambos os relacionamentos. A adoção de um alias municipal, do deflator nacional e da ponderação dos preços exige decisão explícita. O parecer técnico é favorável ao encerramento da descoberta pelo proprietário.

## Escopo aprovado e evidências por fase

O trabalho individual de Engenharia de Dados da UNIFOR investiga preços nominais e comparáveis ao longo do tempo, com abrangência Brasil e foco no Ceará e no Nordeste. O proprietário aprovou Python-first, CSV/JSON/Parquet, custo financeiro zero, DVC, pre-commit, testes, documentação interna em português e README bilíngue. Python 3.13.2 é preferencial, condicionado à compatibilidade na F05. As decisões de escopo, o aceite de uma fase e o estado da implementação são registros distintos. [Contexto](../PROJECT_CONTEXT.md) · [Decisões DEC001–020](../DECISIONS.md)

| Fase | Resultado documentado | Estado em 04/12/2026 |
|---|---|---|
| F02.0 | Sete notebooks, 299 células, 208 competências, 17 requisitos oficiais e 239 IDs de rastreabilidade. [Reconciliação documental](F02_0_REVIEW_RECONCILIATION.md) | APPROVED pelo proprietário |
| F02.1 | IBGE e BCB acessíveis. ANP com listagem oficial e HEAD 403 nos três ZIPs. A reconciliação local satisfez a condição de integridade dos arquivos fornecidos. [Sondagem](F02_1_SOURCE_VALIDATION_REPORT.md) · [Reconciliação da ANP](F02_1_SOURCE_RECONCILIATION.md) | APPROVED pelo proprietário |
| F02.2 | Três ZIPs manuais da ANP e dois corpos JSON obtidos por GET 200. 15 critérios PASS. Manifesto com proveniência, bytes e SHA-256. [Aquisição](F02_2_DATA_ACQUISITION_REPORT.md) · [Manifesto](../../reports/discovery/acquisition_manifest.json) | APPROVED pelo proprietário |
| F02.3 | Leitura integral, schemas e distribuições, preços e ausências, 27 itens de qualidade e 26 critérios PASS. [Perfilamento](F02_3_DATA_PROFILING_REPORT.md) · [Resumo](../../reports/discovery/profiling_summary.json) | APPROVED pelo proprietário em 04/12/2026 |
| F02.4 | Relações geográfica e mensal N:1, unicidade pós-normalização, 18 fatores validados, ponderação e pareamento medidos. [Relatório de viabilidade](F02_4_INTEGRATION_FEASIBILITY_REPORT.md) · [Análise](INTEGRATION_ANALYSIS.md) | READY FOR REVIEW, 25 critérios PASS |
| F02.5 | Resultados e decisões pendentes consolidados após a conclusão técnica da F02.4. [Pauta para o proprietário](PENDING_BUSINESS_DECISIONS.md) | READY FOR REVIEW, aceite formal pendente |

O enunciado exige pipeline Python modular com orientação a objetos, exceções, decoradores, outros padrões, pacote e registro em arquivo. O trabalho é individual, com extração de pelo menos 10.000 linhas, transformação e carga derivadas, submissão no ambiente da disciplina, repositório público GitHub e README com instruções até 10/12/2026. A rubrica distribui 4/4/2 pontos. Os snapshots superam o mínimo em volume disponível. A entrega acadêmica ainda requer evidência de execução do ETL. Os 208 tópicos e os 239 IDs conservam o estado PENDING. As modalidades A, B e C foram aprovadas pelo proprietário. [Requisitos e células de origem](../ACADEMIC_REQUIREMENTS.md) · [Checklist](../COURSE_CHECKLIST.md) · [Matriz](../TRACEABILITY_MATRIX.md)

## Fontes, volumes e contratos observados

| Fonte | Aquisição, volume e cobertura | Campos, grão e papel |
|---|---|---|
| ANP · preços de combustíveis automotivos | Três ZIPs com um CSV cada. 429.523, 384.208 e 422.412 registros estruturais por semestre. 207.749.097 bytes descompactados. Coletas de 01/01/2025 a 30/06/2026, com 27 UFs e cinco regiões. | 16 colunas textuais em ordem constante, UTF-8 BOM, CRLF, ponto e vírgula. Região, UF, município, revenda, CNPJ, logradouro, número, complemento, bairro, CEP, produto, data, venda, compra, unidade e bandeira. Observação candidata por estabelecimento × produto × dia × unidade. |
| IBGE · Localidades | 2.470.039 bytes JSON, cadastro observado em 04/12/2026. 5.571 municípios, 27 UFs e cinco regiões. | Array com id, nome, microrregião e região imediata. Ambos os ramos contêm UF e região. Um registro por código. 5.570 pares de ramos concordantes e um fallback de Boa Esperança do Norte (MT). |
| BCB · SGS 433 | 668 bytes JSON. 18 referências mensais nacionais de janeiro/2025 a junho/2026, sem lacunas nem repetições. | Array de data e valor textuais. Data no dia 01, valor percentual com ponto. Uma taxa mensal do IPCA produzido pelo IBGE e disponibilizado pelo BCB. |

Os cinco snapshots ocupam 36.225.939 bytes. Os SHA-256 locais coincidiram com o manifesto antes e depois dos ensaios de integração. O dicionário registra tipos originais e candidatos. [Catálogo, acessos e limites](SOURCE_CATALOG.md) · [Dicionário por campo](DATA_DICTIONARY_DRAFT.md)

## Resultados comprovados e hipóteses de tratamento

- **Elegibilidade e unicidade.** Dos 1.236.143 registros CSV, 9.114 têm os 16 campos vazios, todos no final de 2025.1. Dos 1.227.029 com conteúdo, todos têm CNPJ, produto, dia e unidade elegíveis. Após normalização de apresentação, a combinação permaneceu única, com zero colisões ou conflitos de preço. A unicidade está demonstrada para estes arquivos.
- **Geografia.** Zero vínculos literais. Caixa recuperou 716.816 observações, acentos elevaram o resultado a 1.224.409. Um alias documentado de Santana do Livramento/RS acrescentou 2.620. Com ele, 419/419 chaves e 1.227.029/1.227.029 linhas têm uma correspondência, zero ambíguas e zero sem vínculo. Nordeste teve 238.103 linhas em 91 municípios e Ceará, 35.154 em 11. Todas as observações desses dois recortes resolveram sem alias. A ligação preservou ordinais e quantidade.
- **Economia.** A associação pela competência da coleta preservou todas as linhas elegíveis e encontrou exatamente uma taxa por mês. Propõe-se junho/2026 como base e acumulação composta somente para os meses posteriores à coleta até a base, mantendo taxas negativas. O fator de janeiro/2025 é 1,076001909 na apresentação, o de maio/2026 é 1,0016 e o da base é 1. Os 18 foram confrontados com frações exatas. A adoção da metodologia ainda está pendente. [Fatores e exemplos](../../reports/discovery/ipca_factors_exploratory.json)
- **Qualidade e tratamento candidato.** As linhas de largura irregular somam zero. Separar o bloco sem conteúdo dos fatos permitiria conservar o total estrutural. Valor de Compra indisponível em todo o recorte inviabiliza margem. Complemento ausente em cerca de 77% é candidato a opcional. Preservar identificadores com zeros iniciais. Os dois rótulos de GNV permitem propor BRL/m³ para 26.677 linhas. A classificação de 22.139 vendas pelos limites IQR sinaliza revisão, sem justificar sua exclusão automática. [27 itens reconciliados](DATA_QUALITY_INVENTORY.md)
- **Limites territoriais.** A referência IBGE é posterior às coletas. Correspondência de grafia e código identifica um candidato no cadastro adquirido. A estabilidade de limites e vigência ao longo dos 18 meses continua NOT VERIFIED. A análise alcança 419 dos 5.571 municípios no cadastro e 11 dos 184 no Ceará. A cobertura representa localidades pesquisadas. [Análise territorial](INTEGRATION_ANALYSIS.md)

## Produtos e interpretação

Os 12 produtos tecnicamente viáveis no recorte incluem histórico integrado, séries mensais por produto e unidade, indicadores municipais, estaduais e regionais/nacionais, comparações CE–NE–BR, recortes por bandeira, dispersão, preços em reais de mês-base, relação etanol–gasolina comum, cobertura amostral e relatório de qualidade. Cada família tem pergunta, fonte, grão, agregação e restrições documentadas. O catálogo definitivo depende de priorização. [Avaliação individual dos 12 produtos](F02_4_INTEGRATION_FEASIBILITY_REPORT.md)

As médias representam coletas. Não há volume de venda para estimar o preço médio efetivamente pago pelos consumidores. A diferença entre a média das observações e a média com peso igual para cada município chegou a R$ 0,1199/L para gasolina comum no Ceará em fevereiro/2025. Na comparação de etanol com gasolina comum, 6.872 municípios-mês e 268.098 postos-dia têm os dois produtos. Essas granularidades respondem a perguntas diferentes. Indicadores locais de poder de compra requerem ressalva de que o IPCA usado é nacional. [Métricas e sensibilidades](../../reports/discovery/integration_metrics.json)

## Viabilidade, reprodução e riscos remanescentes

O perfilamento mediu 267,86 s e pico residente de 1,27 GiB. O ensaio final de integração percorreu os três arquivos em fluxo e mediu 13,80 s antes da gravação e pico residente de 262,59 MiB. As dimensões municipal e mensal couberam em memória. Processar por semestre permitiu limitar o estado de unicidade. Para lotes menores, índices de chaves e estatísticas globais precisam atravessar fronteiras de lote. A execução comprovou leitura e agregação com a biblioteca padrão. Tempo e armazenamento de Pandas, Parquet e DVC na máquina seguem NOT VERIFIED.

A reprodução candidata combina Git para código e metadados, DVC local gratuito para cópias autorizadas, instruções de obtenção na fonte, manifesto e comparação de hashes. O acesso automatizado aos ZIPs ANP continua NOT VERIFIED e a via local manual foi aprovada em DEC019. Revisões dos serviços podem mudar os bytes, e um remoto local precisa de acesso autorizado para restauração. A licença específica e a redistribuição pública dos originais e derivados permanecem NOT VERIFIED nas três fontes. A publicação futura exige revisão de privacidade e autorização. [Estratégia e estimativa de espaço](F02_4_INTEGRATION_FEASIBILITY_REPORT.md) · [Condições por fonte](SOURCE_CATALOG.md)

## Decisões e parecer

Dezenove propostas separam escolhas de tratamento, identidade, geografia histórica e alias, domínios, base monetária, precisão, ponderação, pareamento, priorização, cobertura, qualidade, versionamento e publicação. Cada uma apresenta alternativas, recomendação, impacto e teste candidato. DEC001–019 conservam as respectivas condições e DEC020 continua proposta de desenho. [Lista de propostas](PENDING_BUSINESS_DECISIONS.md) · [Registro vigente](../DECISIONS.md)

A evidência sustenta submeter a descoberta ao aceite formal. A escolha do estimando, o tratamento das exceções e as condições de distribuição precisam integrar as decisões futuras. F02.4 e F02.5 aguardam o proprietário. F03 permanece PENDING.

| ID | Critério | Estado | Evidência de verificação |
|---|---|---|---|
| AC01 | Consolidação das fases | PASS | Linha do tempo F02.0–F02.4 e estado de cada entrega. |
| AC02 | Evidências e referências | PASS | Manifesto, perfis, sondagens históricas e integrações referenciados. |
| AC03 | Três fontes | PASS | Contratos, método de aquisição, alcance e limitações por fonte. |
| AC04 | Métricas consolidadas | PASS | Reconciliação Brasil/NE/CE e referência aos recortes completos. |
| AC05 | Qualidade e riscos | PASS | 27 itens e riscos de vigência, cobertura, licença e interpretação. |
| AC06 | Produtos candidatos | PASS | 12 famílias avaliadas e análise de sensibilidade. |
| AC07 | Decisões pendentes | PASS | 19 propostas identificadas individualmente. |
| AC08 | Restrições acadêmicas | PASS | Sete notebooks preservados, checklist com 208 e matriz com 239 IDs PENDING. |
| AC09 | Propostas e decisões | PASS | Registro DEC distinto da pauta PROP, com formalização reservada ao proprietário. |
| AC10 | Limite da fase | PASS | Somente descoberta, documentação e evidências exploratórias. F03 PENDING. |
