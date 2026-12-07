# Especificação de requisitos do FPIP

**Baseline para revisão · 05/12/2026.** O proprietário encerrou a F02 e autorizou a engenharia de requisitos. A especificação abrange a entrega individual até 10/12/2026, com 4 pontos de extração, 4 de transformação e 2 de carga. O estado de implementação de cada requisito aplicável é PENDING. O estado da fase é registrado no [relatório F03](F03_REQUIREMENTS_REPORT.md).

As fontes principais na coluna de origem são decisões do proprietário, células do enunciado identificadas por REQ ou seções da autorização F03 de 05/12/2026. MUST é obrigatório. SHOULD é recomendado se houver capacidade após as obrigações. COULD é evolução opcional. OUT OF SCOPE delimita exclusões. As 208 competências têm demonstração obrigatória, inclusive quando exercitam ferramentas alternativas em ambiente acadêmico isolado. [Decisões](../DECISIONS.md) · [Enunciado rastreado](../ACADEMIC_REQUIREMENTS.md)

## Requisitos funcionais

| ID | Prioridade | Capacidade | Resultado exigido | Fonte principal |
| --- | --- | --- | --- | --- |
| RF-001 | MUST | Aquisição das três fontes | Obter ZIP automotivo ANP nos três semestres e respostas oficiais de Localidades e SGS 433. Aceitar originais manuais ANP com proveniência, método, recorte e registro da falha HTTP. | DEC009 DEC019 |
| RF-002 | MUST | Integridade e manifesto | Conferir tamanho e SHA-256 antes de consumir cada arquivo e identificar revisão divergente. | DEC037 |
| RF-003 | MUST | Contrato estrutural | Validar membro e CRC do ZIP, cabeçalho e largura, codec, delimitador, raiz JSON, tipos e campos estruturais. Registrar fonte e posição de erro. | F03 §7 |
| RF-004 | MUST | Extração e volume | Materializar evidência de extração por arquivo com ordinais e contagem efetiva, excluindo cabeçalho. Demonstrar pelo menos 10.000 linhas no conjunto das fontes da entrega. | REQ-010 REQ-011 |
| RF-005 | MUST | Identidade e linhagem | Atribuir origem estável a cada registro e derivar a chave de negócio. Conferir unicidade por execução e preservar caminho de volta à entrada. | DEC025 |
| RF-006 | MUST | Elegibilidade por uso | Aplicar a classificação de linha e os oito contratos de finalidade, guardando os motivos por origem. | DEC022 |
| RF-007 | MUST | Compra indisponível | Registrar compra no schema de origem e excluí-la do conjunto analítico principal e dos indicadores dependentes de custo. | DEC023 |
| RF-008 | MUST | Duplicidade e conflito | Classificar repetições antes de agregar, selecionar representante de cópia exata e manter proveniência e divergências. | DEC024 |
| RF-009 | MUST | CNPJ e CEP | Normalizar identificadores conforme formato, dígitos verificadores e preservação textual. | DEC026 |
| RF-010 | MUST | Dimensão IBGE | Resolver identidade e hierarquia pelos dois ramos, datar o cadastro e detectar divergências e colisões dentro de UF. | DEC027 |
| RF-011 | MUST | Vínculo territorial | Relacionar por município e UF com alias versionado, emitir estado por origem e verificar preservação N:1. | DEC028 |
| RF-012 | MUST | Produto e unidade | Converter os seis rótulos conhecidos e suas unidades compatíveis conservando originais. | DEC029 |
| RF-013 | MUST | Preço e extremos | Interpretar venda decimal positiva e classificar sinais IQR por semestre, produto e unidade. | DEC030 |
| RF-014 | MUST | Competência e referência | Derivar AAAA-MM da data civil e relacionar à única taxa mensal da referência. Medir cobertura. | DEC031 |
| RF-015 | MUST | Correção monetária | Gerar fatores por encadeamento e manter preço nominal, fator e preço de junho/2026. | DEC031 |
| RF-016 | MUST | Precisão e persistência | Aplicar contexto 34, escalas e arredondamento declarados. Reagregar os dados canônicos após reimportação. | DEC032 |
| RF-017 | MUST | Indicadores territoriais | Gerar por mês e unidade os quatro níveis territoriais, duas ponderações, distribuição e comparações CE/NE/BR. | DEC033 |
| RF-018 | MUST | Indicadores por bandeira | Calcular estatísticas e suporte por bandeira original, produto/unidade, mês e território. | DEC039 |
| RF-019 | MUST | Pareamento etanol–gasolina | Gerar média das razões no posto/dia e razão das médias municipais mensais com suporte de cada estimando. | DEC034 |
| RF-020 | MUST | Qualidade e cobertura | Gerar métricas por origem, regra, escopo e suporte, reconciliando origens únicas e diagnósticos sobrepostos. | DEC036 |
| RF-021 | MUST | Carga dos cinco produtos | Carregar os cinco produtos a partir da transformação correspondente, validando chaves, formatos, contagens e legibilidade dos resultados. | REQ-013 DEC035 |
| RF-022 | MUST | Configuração | Receber caminhos, período, modo de aquisição e contexto de execução documentados. Validar parâmetros antes de usar as fontes. | F03 §8 |
| RF-023 | MUST | Fluxo sequencial | Expor uma entrada documentada para extrair, transformar somente a extração identificada e carregar somente a transformação identificada. | REQ-001 REQ-012 |
| RF-024 | MUST | Falhas e retomada | Classificar falhas por etapa, isolar registros recuperáveis e finalizar ou repetir uma execução sem divulgar artefatos incompletos. | F03 §11 |
| RF-025 | MUST | Registro de execução | Gravar em arquivo eventos com execução, tarefa, horários, duração, contagens, estado e diagnóstico seguro. Instrumentar pelo menos uma operação funcional com um decorador e verificar efeitos, retorno e propagação de erro. | REQ-005, REQ-008 |
| RF-026 | MUST | Restauração real | Versionar com DVC local e restaurar a revisão solicitada em outro diretório, confrontando manifesto e saída funcional. | DEC037 |
| RF-027 | MUST | Demonstração curricular | Manter evidência por ID para os 208 tópicos e pelos critérios oficiais, com demonstrações isoladas quando previstas. | DEC003 DEC015 DEC016 |
| RF-028 | MUST | Revisão para publicação | Gerar inventário de publicação, revisar permissões e privacidade e usar fixtures sintéticas nos testes públicos. | DEC038 |
| RF-029 | MUST | Entrega individual | Preparar README bilíngue executável e evidenciar autoria individual, link público autorizado e submissão no ambiente da disciplina até 10/12/2026. | REQ-009 REQ-014 REQ-015 REQ-016 REQ-017 |
| RF-030 | SHOULD | Contextualização de extremos | Detalhar sinais de preço por UF e mês quando a cobertura permitir. | DEC030 |
| RF-031 | COULD | Visualização suplementar | Oferecer gráfico estático opcional de indicadores mensais com unidade e suporte. | F03 §14 |
| RF-032 | OUT OF SCOPE | Infraestrutura adicional | Dashboard, aplicação web, banco, nuvem, DuckDB, dbt, Spark, Airflow e Docker ficam fora da primeira entrega obrigatória. | DEC006 DEC035 |

## Requisitos não funcionais

| ID | Prioridade | Atributo | Objetivo verificável | Fonte principal |
| --- | --- | --- | --- | --- |
| RNF-001 | MUST | Reprodutibilidade | Reconstituir resultados por versão de código, configuração, snapshots e ambiente documentados. | DEC037 |
| RNF-002 | MUST | Determinismo | Ordenação de processamento e tamanho dos lotes devem preservar fatos, representantes, estatísticas e diagnósticos canônicos. | DEC024 |
| RNF-003 | MUST | Integridade | Exigir origem verificável e vincular cada produto completo ao conjunto de entradas e à versão das regras. | DEC025 DEC037 |
| RNF-004 | MUST | Modularidade e OO | Separar responsabilidades de leitura, transformação e carga em pacote Python, com colaboração entre objetos e fronteiras testáveis. | REQ-002 REQ-003 |
| RNF-005 | MUST | Extensibilidade | Demonstrar substituição de comportamento por interface verificável, usando padrão além de Decorator. | REQ-006 DEC015 |
| RNF-006 | MUST | Legibilidade | Código de produção com nomes e documentação proporcionais, Ruff lint e format e revisão humana. | F03 §14 DEC003 |
| RNF-007 | MUST | Testabilidade | Usar pytest e meta inicial de pelo menos 90% de cobertura de linhas executáveis do código de produção, com testes comportamentais obrigatórios. | F03 §13 DEC007 |
| RNF-008 | MUST | Observabilidade | Toda etapa iniciada deve ter estado final verificável ou interrupção detectável, duração e contagens auditáveis. | REQ-008 |
| RNF-009 | MUST | Configurabilidade | Executar a mesma revisão em dois diretórios sem editar código e sem caminhos pessoais em artefatos compartilháveis. | F03 §9 |
| RNF-010 | MUST | Privacidade | Revisar 100% dos arquivos candidatos à publicação. Restringir dados cadastrais, originais, derivados reais, materiais acadêmicos e logs sensíveis até autorização aplicável. | DEC038 |
| RNF-011 | MUST | Segurança | Manter credenciais fora dos artefatos e validar dados/configuração como entrada passiva. | DEC017 DEC038 |
| RNF-012 | MUST | Windows e CI | Comprovar execução em Windows local e em runner CI limpo com instruções reproduzíveis e fixtures públicas sintéticas. | DEC018 F03 §9 |
| RNF-013 | MUST | Duração | Meta inicial de até 900 s para execução integral local sobre a revisão dos snapshots, excluídos instalação e aquisição externa. | F03 §9 |
| RNF-014 | MUST | Memória | Meta inicial de pico residente de até 8 GiB no mesmo cenário integral. | F03 §9 |
| RNF-015 | MUST | Custo | Permitir execução e restauração com custo financeiro incremental R$ 0, em recursos locais e CI gratuito disponível. | DEC010 DEC037 |
| RNF-016 | MUST | Documentação | README inglês/português e documentação interna portuguesa devem cobrir configuração, comando, formatos, diagnóstico e reprodução. | DEC014 REQ-016 |
| RNF-017 | MUST | Empacotamento | Construir pacote instalável e comprovar importação e execução fora da árvore de fontes. | REQ-007 |
| RNF-018 | MUST | Recuperabilidade | Após falha de escrita ou interrupção, o consumidor identifica a última versão completa. Repetição não duplica origens. | F03 §11 |
| RNF-019 | MUST | Controles de integração contínua | Executar Ruff, pre-commit, pytest e GitHub Actions com resultado real rastreável por revisão. | F03 §14 DEC007 |

## Ordem de entrega e medição

Priorizar a entrada executável, três leitores com integridade, extração mensurada, transformação com regras aprovadas e carga verificável dos cinco produtos. Acoplar desde o primeiro incremento as evidências de testes, execução, privacidade e linhagem. Empacotamento, Ruff, pre-commit, GitHub Actions, DVC, README bilíngue, reprodução e demonstrações fazem parte do núcleo obrigatório. O prazo mantém-se em 10/12/2026. O proprietário autoriza cada fase. A arquitetura física segue para decisão na F04.

Medir RNF-013 e RNF-014 no conjunto real identificado pelo manifesto e com armazenamento local. Registrar CPU, RAM física e livre, sistema, versão do Python e dependências, versões de dados/código, método de RSS e estado de cache. Referência da descoberta: Windows x64, i7-13620H e 39,71 GiB visíveis. Capturar tempo monotônico e pico residente desde leitura local até carga verificada, incluindo transformação e escrita dos cinco produtos. Estimar incerteza se o pico for amostrado. Registrar tempos individuais e total. O orçamento é 900 s e 8 GiB. A descoberta mediu outros programas. A conformidade do ETL está PENDING. [Ambiente](../ENVIRONMENT.md) · [Testes e evidência prevista](ACCEPTANCE_CRITERIA.md)

## Estados e recuperação

| Escala | Estado | Condição observável e ação |
|---|---|---|
| Execução | SUCESSO | Cinco produtos completos, íntegros e reconciliados, etapas concluídas e nenhum diagnóstico. |
| Execução | SUCESSO_COM_DIAGNOSTICOS | Mesmo contrato de completude, com exceções individuais contabilizadas e usos dependentes isolados. |
| Uso | INELEGIVEL | Conservar origem, finalidade e todos os motivos. Permitir usos independentes. |
| Origem | REJEITADO | Sem conteúdo ou registro individual estruturalmente inválido e delimitável. Reter posição e motivo primário. |
| Etapa | FALHA_AQUISICAO | Fonte obrigatória indisponível. Registrar tentativa. A via manual ANP pode suprir a entrada se autorizada e íntegra. |
| Etapa | FALHA_INTEGRIDADE | Hash, tamanho ou CRC divergente. Interromper consumo dependente e impedir conclusão da versão. |
| Etapa | FALHA_ESTRUTURAL | Cabeçalho incompatível, documento ilegível ou fronteiras de registro perdidas. Interromper o arquivo e identificar o trecho verificável. |
| Etapa | FALHA_INTEGRACAO | Cardinalidade rompe o contrato ou os totais deixam de reconciliar. Falta de vínculo individual diagnosticada é recuperável. |
| Etapa | FALHA_PERSISTENCIA | Escrita, reabertura, schema ou confirmação de produto obrigatório falhou. Bloquear visibilidade da nova versão como completa. |

O registro de execução associa às etapas início, término, conclusão, falha ou etapa dependente não executada. Em interrupção abrupta, início sem fechamento e ausência da confirmação do conjunto identificam a tentativa incompleta. Na repetição, validar entradas e versões, tratar artefatos intermediários como pertencentes à tentativa e preservar a última saída completa. Permitir acesso ao novo conjunto somente após verificar todos os produtos e a reconciliação. A escolha do mecanismo físico de publicação local fica para a F04. Divulgação externa requer autorização própria.
