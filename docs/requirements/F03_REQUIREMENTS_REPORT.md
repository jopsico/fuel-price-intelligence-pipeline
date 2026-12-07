# F03 · Relatório de engenharia de requisitos

**05/12/2026 · READY FOR REVIEW · 28 PASS, 0 FAIL, 0 NOT VERIFIED nos critérios documentais.** O proprietário aprovou F02.4 e F02.5, encerrou formalmente a F02 e autorizou a F03. A especificação está pronta para revisão pelo proprietário e para subsidiar o desenho após autorização. O aceite do software e a evidência de implementação continuam PENDING. A F04 está PENDING. [Status vigente](../PROJECT_STATUS.md)

## Baseline para revisão

| Objeto | Quantidade e alcance |
|---|---|
| Requisitos funcionais | 32 RF, incluindo obrigação de fluxo executável, 10.000 linhas extraídas operacionalmente, transformação derivada da extração, carga derivada da transformação e limite de escopo. |
| Requisitos não funcionais | 19 RNF com verificações de integridade, execução, manutenção, proteção, custo, portabilidade e recuperação. |
| Regras e decisões | 19 RB vinculadas a 19 PROP e 19 novas decisões do proprietário, DEC021–DEC039. DEC020 continua proposta de desenho. |
| Produtos | DP-01 Integrated Fuel Prices, DP-02 Territorial Price Indicators, DP-03 Market & Brand Indicators, DP-04 Ethanol–Gasoline Comparison e DP-05 Data Quality & Coverage. Cobrem as 12 famílias estudadas na F02. |
| Contratos | 13 CD. Três entradas, extração, normalização, dimensão municipal, referência mensal, histórico integrado, rejeitados, indicadores territoriais, por bandeira, pareados e métricas de qualidade/execução. |
| Aceite futuro | 63 TA, dos quais 51 associados diretamente aos requisitos e 12 transversais. 27 itens DQ rastreados individualmente e achados complementares da F02.4 cobertos. |
| Cobertura acadêmica | 208 competências: 131 em A (funcional), 69 em B (demonstração executável), 8 em C (fundamentação). Os 17 requisitos oficiais e os 239 IDs da matriz acadêmica foram preservados, todos PENDING para implementação. |
| Prioridade | 29 RF + 19 RNF MUST. RF-030 SHOULD para contextualização adicional de extremos. RF-031 COULD para gráfico estático suplementar. RF-032 OUT OF SCOPE para dashboard e infraestrutura adicional. |

O enunciado estabelece entrega individual no ambiente da disciplina até 10/12/2026, link de repositório público autorizado e README com instruções. A rubrica prevê 4 pontos para extração, 4 para transformação e 2 para carga. A F03 definiu os critérios para comprovar a cadeia por uma entrada documentada. A avaliação prática do proprietário ainda exigirá os artefatos e respectivos registros. [Enunciado](../ACADEMIC_REQUIREMENTS.md) · [Plano individual por célula](ACADEMIC_DEMONSTRATION_PLAN.md)

## Resoluções aprovadas

| Proposta | Decisão vigente | Regra | Objeto |
| --- | --- | --- | --- |
| PROP-001 | DEC021 | RB-001 | Linhas sem conteúdo |
| PROP-002 | DEC022 | RB-002 | Elegibilidade |
| PROP-003 | DEC023 | RB-003 | Compra |
| PROP-004 | DEC024 | RB-004 | Duplicidades |
| PROP-005 | DEC025 | RB-005 | Identidade |
| PROP-006 | DEC026 | RB-006 | CNPJ e CEP |
| PROP-007 | DEC027 | RB-007 | Geografia |
| PROP-008 | DEC028 | RB-008 | Alias e vínculo esquerdo |
| PROP-009 | DEC029 | RB-009 | Produtos e unidades |
| PROP-010 | DEC030 | RB-010 | Preços e IQR |
| PROP-011 | DEC031 | RB-011 | Deflator |
| PROP-012 | DEC032 | RB-012 | Precisão monetária |
| PROP-013 | DEC033 | RB-013 | Pesos territoriais |
| PROP-014 | DEC034 | RB-014 | Razão etanol–gasolina |
| PROP-015 | DEC035 | RB-015 | Cinco famílias |
| PROP-016 | DEC036 | RB-016 | Suporte e reconciliação |
| PROP-017 | DEC037 | RB-017 | Reprodução e DVC |
| PROP-018 | DEC038 | RB-018 | Privacidade e autorização |
| PROP-019 | DEC039 | RB-019 | Bandeira e cobertura |

O texto aprovado e as condições encontram-se no registro de decisões. As escolhas técnicas de especificação, como o desempate lexical das cópias e a origem dos decimais de agregação, integram a baseline submetida a revisão. [Decisões do proprietário](../DECISIONS.md) · [Contrato das regras](BUSINESS_RULES.md) · [Histórico das propostas](../discovery/PENDING_BUSINESS_DECISIONS.md)

## Evidência factual e limites

Os cinco snapshots representam três fontes. A ANP contém 1.236.143 registros, 16 campos e seis combustíveis. A reconciliação separa 1.227.029 observações com conteúdo de 9.114 registros vazios. Nas referências da F02.4, 419 municípios se relacionam ao IBGE entre 5.571 localidades de 27 UFs e cinco regiões. As 18 competências de janeiro/2025 a junho/2026 cobrem todas as linhas elegíveis. O vínculo territorial completo usa 2.620 ocorrências do alias do RS. As chaves normalizadas elegíveis tiveram zero colisões. A amostra contém 26.677 observações por m³ e 1.200.352 por litro, 22.139 sinais IQR de venda, 268.098 pares completos posto–dia e 6.872 municípios-mês com ambos os combustíveis. Estes oráculos pertencem aos hashes documentados. [Manifesto](../../reports/discovery/acquisition_manifest.json) · [Contagens e chaves](../../reports/discovery/integration_metrics.json) · [Perfilamento](../discovery/F02_3_DATA_PROFILING_REPORT.md)

**Distinções verificadas durante a leitura.** O perfil conta registros completos de CSV e inclui o bloco vazio entre registros estruturalmente válidos. A F03 define sua exclusão dos fatos e a contagem única por origem. O fator exploratório de alta precisão contém mais casas que a escala candidata de persistência. A verificação futura compara ambos na mesma escala. Na descoberta, “pares posto–dia” foram contados dentro do município resolvido pelo ensaio. A regra principal aprovada usa CNPJ e dia. Eventual diferença por localidade conflitante requer reconciliação por origem, com bloqueio no recorte territorial afetado. [Script do ensaio](../../scripts/discovery/assess_integration.py) · [Fatores exploratórios](../../reports/discovery/ipca_factors_exploratory.json) O relatório de aquisição descreve uma UF que exigiu o ramo alternativo. A unidade de registro verificável é um município, Boa Esperança do Norte (5101837), cuja UF é MT. [Aquisição histórica](../discovery/F02_2_DATA_ACQUISITION_REPORT.md)

## Metas, riscos e pendências

- **Qualidade.** Meta inicial de cobertura ≥90% das linhas executáveis de produção, acompanhada de testes comportamentais de todos os MUST. Provar restauração DVC dos originais autorizados em diretório separado com os cinco hashes. Demonstrar Ruff, pre-commit, pytest, empacotamento e GitHub Actions em funcionamento.
- **Desempenho.** Orçamentos iniciais de 15 minutos e 8 GiB residentes para o ETL integral local, excluídas instalação e aquisição externa. Registrar hardware, versões, carga e instrumento de medição. Os 13,80 s e 262,59 MiB medidos na F02.4 correspondem ao ensaio de integração. Desempenho e cobertura do software definitivo aguardam medição.
- **Acesso e publicação.** HTTP automatizado dos ZIPs ANP, licença específica das três fontes e redistribuição de derivados reais continuam NOT VERIFIED. A via manual local é aceita. As alternativas para a entrega pública são publicar código, documentação segura e fixtures sintéticas autorizadas, ou acrescentar derivados após comprovação e autorização. Recomenda-se a primeira opção enquanto a segunda carecer de evidência.
- **Território e amostra.** O cadastro IBGE foi observado em 04/12/2026. A equivalência documental do alias foi aprovada. A vigência territorial histórica continua NOT VERIFIED. Usar a versão observada e explicitar o limite. Se um novo objetivo exigir reconstrução territorial por competência, submeter essa ampliação ao proprietário. Ponderação por coletas e ponderação por município descrevem amostras diferentes.
- **Precisão e persistência.** F04 deverá validar alternativas de representação lógica compatíveis em CSV/JSON/Parquet e os tipos físicos disponíveis. A especificação para revisão usa o nominal original e o real canônico a oito casas como entradas dos agregados. Para gerar esse real, usa o fator interno de 34 dígitos. Recalcular a partir das taxas supera a perda de precisão do fator exportado a até 15 casas. Recomenda-se validar com os testes de empates, taxa negativa e ida e volta antes de firmar escalas físicas.
- **Ambiente e prazo.** Compatibilidade das dependências com Python 3.13.2 e restauração real são pendências experimentais futuras. Validar em ambiente isolado quando a fase correspondente for autorizada. Manter os 48 MUST no planejamento até 10/12/2026, com evidências desde o primeiro incremento. A escolha do mecanismo de escrita consistente, leitura por lotes e fronteiras de componentes cabe à F04.

## Arquivos e verificação

Foram criados os oito documentos da pasta de requisitos: [especificação](REQUIREMENTS_SPECIFICATION.md), [regras](BUSINESS_RULES.md), [contratos](DATA_CONTRACTS.md), [catálogo de produtos](DATA_PRODUCTS_CATALOG.md), [critérios de aceitação](ACCEPTANCE_CRITERIA.md), [matriz de requisitos](REQUIREMENTS_TRACEABILITY_MATRIX.md), [plano acadêmico](ACADEMIC_DEMONSTRATION_PLAN.md) e este relatório.

Foram atualizados o [registro de decisões](../DECISIONS.md), o [status](../PROJECT_STATUS.md), o [contexto](../PROJECT_CONTEXT.md), o [roadmap](../ROADMAP.md), a [checklist](../COURSE_CHECKLIST.md), a [matriz acadêmica](../TRACEABILITY_MATRIX.md), o [histórico das propostas](../discovery/PENDING_BUSINESS_DECISIONS.md) e o [README bilíngue](../../README.md).

A revisão documental leu os Markdown em UTF-8, comparou os conjuntos de IDs das matrizes e verificou referências cruzadas, contagens por prioridade/modalidade, posições acadêmicas e links relativos. A conferência de integridade usou SHA-256 dos originais e dos artefatos históricos e confrontou os totais de referência com os JSONs existentes. Os testes TA são critérios de execução futura. O estado PASS abaixo se aplica à especificação. A inspeção usou leitura local com PowerShell e verificadores Node em memória. Foram resolvidos 90 links locais e conferidas 398 referências de célula no plano dos 208 tópicos e 17 obrigações. A comparação linha a linha confirmou as 208 linhas originais da checklist e as 239 da matriz. O confronto de SHA-256 cobriu os cinco snapshots, sete notebooks e o histórico técnico. Como conferências pontuais, a partir da raiz podem-se usar `Get-FileHash -Algorithm SHA256 -LiteralPath data/raw/anp/ca-2025-01.zip` e `rg -c "^\| AC[0-9]{2} " docs/requirements/F03_REQUIREMENTS_REPORT.md`.

| ID | Critério documental | Resultado | Evidência |
|---|---|---|---|
| AC01 | Aceite formal da descoberta | PASS | Status registra F02.4, F02.5 e encerramento F02 em 05/12/2026. |
| AC02 | Resolução das propostas | PASS | 19 linhas PROP com resolução vigente e referência DEC. |
| AC03 | IDs de decisão | PASS | Maior ID prévio DEC020, novos DEC021–039 em sequência e sem sobreposição. |
| AC04 | Requisitos funcionais | PASS | 32 RF, uma capacidade e um cenário por ID. |
| AC05 | Requisitos não funcionais | PASS | 19 RNF, objetivos e métodos de avaliação explícitos. |
| AC06 | Regras de negócio | PASS | 19 RB com condições, comportamentos, exceções e testes. |
| AC07 | Contratos de entrada | PASS | CD-001 a CD-003 e dicionário com campos observados. |
| AC08 | Contratos das saídas | PASS | CD-008 a CD-013 cobrem histórico, rejeições e quatro famílias derivadas. |
| AC09 | Granularidade e chaves | PASS | Cada um dos 13 contratos explicita grão e identidade. |
| AC10 | Cinco famílias de produtos | PASS | DP-01 a DP-05 com vínculos aos 12 usos da descoberta. |
| AC11 | Métodos analíticos | PASS | Pesos por observação/município, quartis tipo 7, dispersão e dois estimandos de razão. |
| AC12 | Correção monetária | PASS | SGS 433, junho/2026, intervalo (t,T], taxas negativas, escalas e oráculo. |
| AC13 | Elegibilidade e rejeição | PASS | Oito finalidades, motivo primário e diagnósticos sobrepostos. |
| AC14 | Duplicidades e conflitos | PASS | Cinco classes, escolha determinística de representante e efeito por uso. |
| AC15 | Qualidade e cobertura | PASS | Denominadores, cobertura municipal versionada e fronteiras de baixo suporte. |
| AC16 | 27 itens DQ | PASS | Inventário completo em critérios de aceite com regra, requisito e teste. |
| AC17 | Critérios verificáveis | PASS | 63 TA com cenário e resultado esperado. |
| AC18 | Estratégia de testes | PASS | Fixtures positivas, negativas e limítrofes, regressões reais, falhas, integridade, reprodução e ponta a ponta. |
| AC19 | 208 conteúdos | PASS | Uma modalidade principal, célula, aplicação, prova, verificação, dependência e estado por ID. |
| AC20 | 17 requisitos oficiais | PASS | REQ-001 a REQ-017 com célula, vínculo e aceite futuro. |
| AC21 | 239 IDs acadêmicos | PASS | Conjunto de identificadores original preservado e estados PENDING. |
| AC22 | Reprodução e DVC | PASS | Restauração independente, manifesto, hashes e versão de dados. |
| AC23 | Privacidade e publicação | PASS | Revisão e autorização por artefato, licenças pendentes e CI com fixtures sintéticas. |
| AC24 | Priorização | PASS | 48 MUST, um SHOULD, um COULD e uma exclusão explícita. |
| AC25 | Integridade das matrizes | PASS | IDs únicos por registro primário, referências resolvidas e correspondência aos cadastros. |
| AC26 | Escopo documental | PASS | Alterações delimitadas a documentos. Hashes de originais, scripts e evidências históricas conferidos. |
| AC27 | Fase posterior | PASS | F04 PENDING, somente recomendações de transição. |
| AC28 | Relatório da fase | PASS | Síntese, evidências, limites, pendências e matriz de aceite neste documento. |

**Parecer técnico.** A baseline permite revisar a transição para arquitetura com requisitos, regras, produtos e critérios identificados. A aprovação formal da F03 e a autorização da F04 pertencem ao proprietário.
