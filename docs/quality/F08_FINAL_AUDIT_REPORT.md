# F08 · Auditoria final do FPIP

**07/12/2026 · READY FOR REVIEW.** O proprietário aprovou formalmente a F07 com 16 PASS e autorizou a auditoria. A conclusão técnica da F08 aguarda seu aceite. A preparação, a publicação e a submissão efetivas dependem de autorização da F09. Prazo acadêmico de 10/12/2026.

## Critérios de auditoria

| Critério | Resultado | Evidência |
| --- | --- | --- |
| AUD-01 · Originais e enunciado | PASS | Sete notebooks, 299 células e sete hashes históricos coincidentes. Conferidos os requisitos do enunciado nas células PRJ 1 e 5 e o caráter opcional da árvore sugerida em PRJ 3. |
| AUD-02 · Rastreabilidade | PASS | 208 conteúdos iguais em checklist, matriz e plano. 239 IDs únicos na matriz, 17 requisitos oficiais no plano e 63 TAs iguais no catálogo e na reconciliação. Tipos e índices das referências diretas explícitas da matriz conferidos nos originais. |
| AUD-03 · Evidência acadêmica | PASS | 206 conteúdos integrais e dois adiados para F09. Condições dos três TAs parciais e do condicional explicitadas abaixo. |
| AUD-04 · Contratos e produtos | PASS | Manifesto canônico inspecionado e reconciliado com F06.3–F06.7. Sete arquivos em cinco produtos, com contagens e diagnósticos coerentes. |
| AUD-05 · Metodologia e desempenho | PASS | Revisão dos universos, junções, composição IPCA, estimandos, comparação lógica e medições aprovadas. Limites da amostra e da vigência do IBGE registrados. |
| AUD-06 · CLI, instalação, DVC e CI | PASS | CLI e configuração compatíveis com os caminhos documentados. Restauração DVC e teste de equivalência reutilizados. Logs finais da F07 aprovados em Linux e Windows. |
| AUD-07 · Publicação segura | PASS | Main privada confirmada e divergência inventariada. Condições das fontes e exclusões identificadas. Publicação de dados sem permissão demonstrada fica fora da entrega. |
| AUD-08 · Prontidão para F09 | PASS | Checklist executável e plano de sincronização preparados. O resultado avalia a auditoria e preserva os bloqueios de liberação e submissão. |

## Auditoria acadêmica

Foram confrontados A01 (20 células), A02 (70), A03 (83), MOD (37), PAC (64), TST (18) e PRJ (7), os IDs e suas evidências acumuladas. A distribuição permanece A 127, B 73 e C 8. São 125 A integrais e dois adiados, 73 B integrais e oito C integrais. A descreve aplicação funcional, B abrange demonstrações executáveis isoladas e C contempla fundamentação revisável. O enunciado deixa a árvore adaptável. O DVC e os hooks passaram de elementos opcionais da árvore sugerida a compromissos próprios do FPIP pela DEC007. A rubrica oficial é extração 4, transformação 4 e carga 2. [Plano acadêmico](../requirements/ACADEMIC_DEMONSTRATION_PLAN.md) · [Matriz dos 239 IDs](../TRACEABILITY_MATRIX.md) · [Demonstrações F06.6](../implementation/F06_6_ACADEMIC_DEMONSTRATIONS_REPORT.md)

| Requisito oficial | Resultado da auditoria |
| --- | --- |
| REQ-001 · pipeline Python | Evidenciado pelo ponto de entrada `fpip run` e orquestração sequencial. |
| REQ-002 · modularização | Evidenciada por módulos de extração, transformação, qualidade e carga, com contratos físicos e interfaces. |
| REQ-003 · orientação a objetos | Evidenciada pelas tarefas, contexto tipado e estratégias de transporte. |
| REQ-004 · tratamento de exceções | Evidenciado por rejeição estrutural, propagação da causa, bloqueio de dependentes e preservação da versão publicada. |
| REQ-005 · decoradores | Evidenciado pelo decorador funcional de observação de tarefas, testes de retorno e propagação. |
| REQ-006 · outros padrões | Evidenciado pela Factory e pela Strategy de transporte exercitadas com o mesmo consumidor. |
| REQ-007 · pacote Python | Evidenciado por sdist, wheel, instalação, import e CLI fora da árvore na F06.7 e F07. |
| REQ-008 · status e logs em arquivo | Evidenciado pelos eventos JSONL com IDs, estados e duração. Os logs reais seguem privados. |
| REQ-009 · trabalho individual | Escopo individual declarado. Confirmação pessoal de autoria e responsabilidade cabe ao proprietário antes da submissão. A trilha Git sustenta a rastreabilidade técnica. |
| REQ-010 · extração | Evidenciada com cinco snapshots de ANP, IBGE e BCB. |
| REQ-011 · 10.000 registros | Evidenciado com 1.241.732 entradas extraídas e teste nas fronteiras 9.999/10.000. |
| REQ-012 · transformação derivada | Evidenciada por linhagem e contratos encadeados entre extração e transformação. |
| REQ-013 · carga derivada | Evidenciada pela reabertura dos cinco produtos e pela validação dos hashes e do ponteiro. |
| REQ-014 · submissão no ambiente virtual | Pendente na F09. Guardar comprovante do portal. |
| REQ-015 · link GitHub público | Pendente na F09. GitHub atual é PRIVATE. Exige alvo aprovado, leitura sem login e inclusão do link no portal. |
| REQ-016 · instruções no README | Instruções existem e o caminho Windows foi comprovado. A validação dos roteiros completos nos dois idiomas permanece em TA-048. |
| REQ-017 · prazo de submissão | Data 10/12/2026 conferida no enunciado. Efetivação depende de comprovante datado na F09. |

| TA | Estado | Condição de encerramento e fase |
| --- | --- | --- |
| TA-027 · demonstração curricular | PARCIAL | Acrescentar evidências por ID para C-QA-002 e C-QA-010 com a publicação autorizada. F09. |
| TA-029 · entrega individual | PARCIAL | Confirmar autoria com o proprietário, seguir instruções nos dois idiomas, verificar link público e guardar recibo datado do portal. F09. |
| TA-048 · documentação e reprodução | PARCIAL | Validar em ambiente limpo o roteiro completo em português e inglês, com cinco saídas, recuperação e limitações. Usar pacote/fixtures e acesso autorizado aos insumos para a parte integral. F09. |
| TA-031 · apresentação por painel | CONDICIONAL | Se o proprietário priorizar painel futuro, confrontar pontos e rótulos com DP-02 no mesmo mês e território. Fora da entrega obrigatória. F09 apenas para eventual priorização pelo proprietário. |

Mantido o balanço de **59 evidenciados, três parciais e um condicional**. [Reconciliação dos 63 TAs](F07_ACCEPTANCE_RECONCILIATION.md)

## Auditoria técnica e analítica

| Produto | Contagem canônica | Interpretação |
| --- | ---: | --- |
| DP-01 · histórico | 1.227.029 | 420.409 + 384.208 + 422.412 linhas em três partições Parquet, uma por semestre. |
| DP-02 · territorial | 86.304 | Mês, território, produto, unidade, medida e ponderação. Médias por observação e equiponderação municipal têm denominadores distintos. |
| DP-03 · bandeiras | 319.450 | Bandeira literal, sem fundir grafias. Ausências diagnosticadas e reconciliadas com o universo elegível. |
| DP-04 · etanol/gasolina | 14.458 | 7.526 linhas de posto–dia por recorte e 6.932 de município–mês por recorte. |
| DP-05 · qualidade | 56.442 | 56.431 métricas intermediárias mais 11 verificações/totais de carga. Eventos operacionais são seção separada. |

- **Extração e linhagem.** 1.241.732 = 1.236.143 ANP + 5.571 IBGE + 18 BCB. A ANP reconcilia 1.236.143 = 1.227.029 integradas + 9.114 rejeitadas exclusivamente por falta de conteúdo. As junções preservaram todas as origens. Houve 1.227.029 vínculos municipais e temporais únicos, 419 chaves municipais e 18 competências. A cobertura observada vale para o recorte e para o cadastro capturado. A vigência histórica da API IBGE permanece sem comprovação. A ausência de compra veda inferir margem. Os 22.139 sinais IQR foram preservados como diagnósticos. [Integração](../implementation/F06_3_DATA_INTEGRATION_REPORT.md) · [Carga](../implementation/F06_5_LOAD_END_TO_END_REPORT.md)
- **IPCA e preços.** Para t até junho/2026, multiplica-se o nominal pelos fatores mensais `1 + IPCA/100` posteriores a t e até a base, cujo fator é 1. Taxas negativas são preservadas. O cálculo usa Decimal com precisão 34 e HALF_UP, fator persistido a 15 casas e real a oito. O IPCA nacional é um deflator temporal. A ponderação do FPIP descreve a amostra e deve ser apresentada com universo e denominadores próprios. [Integração](../implementation/F06_3_DATA_INTEGRATION_REPORT.md) · [Produtos analíticos](../implementation/F06_4_ANALYTICAL_PRODUCTS_REPORT.md)
- **Comparação de combustíveis.** 594.990 candidatas = 536.196 contribuições em 268.098 pares + 55.248 órfãs de gasolina comum + 3.546 de etanol. DP-04 distingue média das razões no pareamento posto–dia e razão das médias em município–mês. Suporte insuficiente é sinalizado, denominador inválido não gera razão e eficiência veicular não integra as fontes. Evitar interpretar as razões como recomendação de abastecimento. [Produtos analíticos](../implementation/F06_4_ANALYTICAL_PRODUCTS_REPORT.md)
- **Reprodução e desempenho.** A F06.5 mediu 267,105 s e 263,640 s, com picos de 3,10 e 3,14 GiB no Windows descrito no relatório. São medições locais com concorrência parcial, abaixo das metas de 15 min e 8 GiB nesse ambiente. A F06.7 restaurou cinco snapshots por SHA-256 e confirmou os cinco produtos por comparação lógica, com campos operacionais variáveis tratados. A CI aprovou 198 testes no Windows e 197 no Linux, mais um teste exclusivo de Windows ignorado no Linux, além de 43 casos acadêmicos por runner e 92,38% de cobertura combinada. [Carga](../implementation/F06_5_LOAD_END_TO_END_REPORT.md) · [DVC](../implementation/F06_7_REPRODUCIBILITY_ENGINEERING_REPORT.md) · [CI final](https://github.com/jopsico/fuel-price-intelligence-pipeline/actions/runs/47916572563)

## Publicação e divergência Git

A consulta ao GitHub confirmou a main `db46645398a2997e460757fbcc4643eaadc3b627` como privada. Na entrada da F08, a comparação com a árvore local encontrou oito documentos atualizados na F07 ainda locais e um delta em `.github/workflows/ci.yml`. O delta do workflow é a correção já presente no remoto saneado, incluindo Ubuntu 24.04 e o disparo manual controlado. Nenhum delta de produção foi encontrado. O HEAD original local `8c56834` corresponde, pela tabela de árvores da F07, ao commit saneado `0cdc3c0`. Não usar a main original como base de merge ou push para o remoto saneado. A branch `qa/f07-regression` e os runs privados ficam como evidência interna. [Correspondência e histórico](F07_QUALITY_ASSURANCE_REPORT.md)

| Inventário | Condição de publicação |
| --- | --- |
| Código próprio, configuração do pacote, testes e exemplos sintéticos, CI, README, contratos e metodologia | Candidatos após revisão da seleção e autorização. A árvore privada tem 132 arquivos, entre eles 35 em `src/`, 16 em `tests/`, sete em `examples/` e 46 em `docs/`. O destino público exige inventário próprio de arquivos e histórico alcançável. |
| Ponteiros DVC, lock, parâmetros e manifesto | Revisar individualmente. Manter referências técnicas somente se úteis e aprovadas. O manifesto pode orientar aquisição pelos canais oficiais. Os ponteiros e o lock não concedem acesso aos objetos privados. |
| Relatórios históricos, notebooks citados e links de CI | Selecionar resumos metodológicos autorizados. Os links para sete JSONs locais de descoberta e para runs privados exigem rótulo de evidência privada ou resumo público autorizado. Não copiar enunciado, células ou saídas do professor. |
| ZIPs, JSONs de aquisição, Parquets e CSVs reais, derivados, notebooks originais, identificadores privados, logs, credenciais e caches | Excluir integralmente. Excluir `.env`, `.dvc/config.local`, configurações Git, remotos locais e material sob `.bootstrap/`. |

### Fontes oficiais e atribuição

| Fonte | Termos encontrados e decisão de auditoria |
| --- | --- |
| ANP · Série Histórica de Preços de Combustíveis | Os termos do portal preveem reprodução sem fins lucrativos com citação clara. A página da série também exibe rodapé CC BY-ND 3.0. O alcance sobre os ZIPs e a autorização de redistribuir transformações permanecem sem confirmação específica. Citar ANP, série, URL, período e data de obtenção. Manter originais e derivados privados. [Série e rodapé](https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/serie-historica-de-precos-de-combustiveis) · [Termos ANP](https://www.gov.br/anp/pt-br/acesso-a-informacao/termos-de-uso-privacidade-e-seguranca-1) |
| IBGE · API de Localidades | O catálogo oficial identifica o IBGE como gestor e descreve a API. A documentação direta teve acesso limitado nesta consulta. Os termos gerais tratam direitos de propriedade intelectual e terceiros. A licença específica da resposta JSON e de derivados permaneceu sem confirmação. Citar IBGE, endpoint nacional e data do snapshot. [Catálogo oficial](https://www.gov.br/conecta/catalogo/apis/registro-referencia-municipios) · [Termos IBGE](https://www.ibge.gov.br/acesso-informacao/acoes-e-programas/politica-de-privacidade.html) |
| BCB · SGS 433, IPCA mensal do IBGE | Os termos do BCB admitem reprodução de conteúdo preservando a integridade e citando a fonte. A ficha oficial confirma o identificador SGS 433. A licença específica da série e a redistribuição de tabelas transformadas seguem sem confirmação. Atribuir o cálculo ao IBGE e a disponibilização ao BCB/SGS 433, com período e consulta. [Ficha SGS](https://www3.bcb.gov.br/sgspub/consultarmetadados/consultarMetadadosSeries.do?method=consultarMetadadosSeriesInternet&hdOidSerieSelecionada=433) · [Termos BCB](https://www.bcb.gov.br/acessoinformacao/politicaprivacidade) |

## Pendências e checklist para F09

- **Bloqueios de publicação.** Obter autorização explícita de F09 e decisão sobre o destino público, a seleção de materiais e a licença do código próprio. A árvore auditada não contém arquivo de licença do projeto. A escolha de licença é decisão do proprietário, distinta das permissões das fontes. O acesso público ao portal da fonte não habilita redistribuição. A entrega de código/fixtures com referências oficiais permite manter os dados reais fora do pacote público.
- **Obrigatório · sincronização.** Após autorização, criar uma branch em clone isolado a partir da main saneada atual, conferir o SHA remoto e aplicar somente mudanças documentais selecionadas da F07/F08 como novos commits com identidade `noreply`. Preservar o workflow já validado e comparar árvores e caminhos. Auditar todos os objetos alcançáveis. Integrar por avanço normal ou PR revisado, sem juntar a ancestralidade local com e-mails privados, sem reescrever históricos ou usar force push. O repositório privado existente pode permanecer privado se o proprietário escolher uma entrega pública separada contendo somente a seleção aprovada.
- **Obrigatório · reprodução para terceiros.** Usar clone limpo sem credenciais, validar instalação/import/CLI e percurso sintético nos dois idiomas. Explicitar requisitos Python, dependências Windows/Linux, modo local, obtenção autorizada dos snapshots, validação por SHA-256, saídas e recuperação. Terceiros com acesso autorizado podem reproduzir as saídas reais. O caminho público deve funcionar com fixtures sem depender do remoto DVC privado. Tratar os links para JSONs privados como evidência interna. Fechar TA-048 com resultados e limitações registradas.
- **Obrigatório · publicação e submissão.** Conferir leitura do destino público em sessão sem login, visibilidade, SHA, caminhos locais ausentes, instruções e referências visíveis. Registrar C-QA-002 pela URL e conteúdo e C-QA-010 pela referência publicada. Confirmar autoria com o proprietário. Submeter o link pelo ambiente virtual até 10/12/2026, validar o conteúdo enviado e guardar comprovante datado no local autorizado. Fechar TA-027, TA-029, REQ-014, REQ-015 e REQ-017 com evidência.
- **Opcional · portfólio.** Painel, imagens e visualização são opcionais. TA-031 só se aplica caso um painel seja priorizado. Dados reais e seus derivados continuam privados.

**Correções documentais da F08.** README atualizado para refletir o estado aprovado do projeto, Python verificado e fronteira entre testes sintéticos e execução com insumos autorizados. Governança atualizada com o aceite da F07 e o resultado da auditoria. Os registros históricos foram preservados. A F08 usou os manifestos e resultados existentes, com leitura dos notebooks e validações estáticas, sem reexecutar ETL, DVC, suítes completas ou CI.
