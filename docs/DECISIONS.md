# Registro de decisões

Registro vigente das decisões do proprietário. Em 04/12/2026, a autorização da F02.1 aprovou DEC008–DEC012 e DEC014–DEC018, com as condições abaixo. Os relatórios históricos da F02.0 preservam os estados anteriores.

| ID | Decisão | Estado vigente | Justificativa ou contexto |
|---|---|---|---|
| DEC001 | Nome Fuel Price Intelligence Pipeline (FPIP) | Aprovado | Identifica o projeto e seus documentos. |
| DEC002 | Dados públicos reais | Aprovado | Vincula as análises a observações verificáveis. |
| DEC003 | Cobertura integral dos conteúdos ministrados | Obrigatório | A entrega também demonstra aprendizagem. |
| DEC004 | Projeto acadêmico e portfólio profissional | Aprovado | Atende à avaliação e à apresentação profissional. |
| DEC005 | Python-first | Aprovado | Alinha a implementação à disciplina. |
| DEC006 | DuckDB, dbt, Airflow e Docker fora do escopo inicial | Aprovado | Delimita a primeira versão. |
| DEC007 | DVC, pre-commit e testes automatizados | Obrigatório | O proprietário exige versionamento de dados e controles de qualidade. |
| DEC008 | CSV, JSON e Parquet como formatos do projeto | Aprovado | Formatos de persistência conforme o uso. |
| DEC009 | ANP, IBGE e BCB como fontes selecionadas | Aprovado, condicionado à validação operacional | A condição inclui acesso, integridade e licenciamento conforme o catálogo. |
| DEC010 | Custo financeiro de R$ 0 | Aprovado | Uso de recursos locais e serviços gratuitos. |
| DEC011 | Abrangência nacional com foco no Ceará e no Nordeste | Aprovado | A cobertura observada depende de cada fonte. |
| DEC012 | Janeiro de 2025 a junho de 2026 | Aprovado | Três semestres e 18 competências mensais. |
| DEC013 | Publicação futura em repositório público no GitHub | Aprovado | Atende ao enunciado e à finalidade de portfólio. Publicação depende de autorização de execução. |
| DEC014 | README em inglês e português, documentação interna em português | Aprovado | README bilíngue e documentação interna no idioma da disciplina. |
| DEC015 | Modalidades de demonstração acadêmica A, B e C | Aprovado | Cobertura integral, com seleção da modalidade conforme o conteúdo. |
| DEC016 | Evidências reais de execução para requisitos funcionais e comportamentos verificáveis | Aprovado | Aceite com resultados observados e rastreáveis. |
| DEC017 | Anonimização e revisão de privacidade antes da publicação | Aprovado | Revisar caminhos, dados, credenciais e materiais históricos. |
| DEC018 | Python 3.13.2 como interpretador preferencial | Aprovado, condicionado à compatibilidade de dependências na F05 | Versão usada nas sondagens da F02.1. |
| DEC019 | Usar originais locais da ANP quando a aquisição automatizada não estiver disponível | Aprovado pelo proprietário em 04/12/2026, condicionado à verificação dos arquivos | Os três ZIPs obtidos manualmente no navegador atenderam à condição de integridade e compatibilidade. Proveniência informada e evidência na reconciliação da F02.1. |
| DEC020 | Estratégias de extração HTTP e local intercambiáveis | Proposto para o desenho futuro | Avaliar na F04 como suportar os dois modos com os mesmos contratos de rastreabilidade e integridade. |

### DEC015 · Modalidades

- **A · Implementação funcional no pipeline.** Fundamentos de Python, funções, ETL, orientação a objetos, SOLID, Strategy, Factory, Decorator, regex, arquivos, logging, exceções, variáveis de ambiente, pacotes Python, DVC, Ruff, pre-commit, pytest, testes unitários, de integração, ponta a ponta e de qualidade de dados, e GitHub Actions são candidatos. A escolha da modalidade para SOLID pode combinar aplicação no código e revisão técnica.
- **B · Demonstração acadêmica executável.** Exercícios de outros domínios adaptados ao FPIP, introspecção, namespace packages, particularidades do Jupyter, ferramentas alternativas de linting, formatação, tipagem e análise estática e, se a arquitetura principal dispensar seu uso, Observer são candidatos. Cada demonstração deve ter instrução de execução e resultado verificável.
- **C · Fundamentação e evidência técnica.** DRY, KISS, PEP 20, separação de responsabilidades, revisão de código, diferenças entre Data Warehouse e Data Mart e justificativas de escolhas técnicas podem ser demonstrados por revisão de arquitetura, código ou documentação. Comportamentos funcionais obrigatórios exigem execução nas modalidades A ou B, conforme o conteúdo.

### DEC016 · Evidência de execução

Registrar o ambiente e as versões relevantes, o comando ou fluxo executado, o cenário, o resultado esperado e o resultado observado. Preservar a saída útil ou a referência à execução, com critérios distintos para sucesso e falha quando aplicável. Usar amostras controladas e relógio simulado onde a validação depender de tempo. O aceite formal continua a cargo do proprietário.

### DEC017 · Privacidade antes da publicação

Substituir caminhos com nomes de usuário por caminhos relativos ou identificadores de ambiente. Revisar credenciais, dados sensíveis, informações pessoais e permissões de redistribuição. Manter originais acadêmicos e registros históricos com identificadores locais fora da versão pública. Verificar o conjunto de arquivos a publicar e conservar a evidência técnica necessária com identificadores anonimizados.

## Resoluções do proprietário em 05/12/2026

A autorização expressa para a F03 aprovou F02.4, F02.5 e o encerramento da F02. O proprietário resolveu individualmente as propostas da descoberta. A tabela registra apenas a autoridade e o alcance dessas resoluções. Os detalhamentos técnicos da F03 aguardam revisão da fase. DEC020 continua proposta para o desenho futuro. [Histórico das propostas](discovery/PENDING_BUSINESS_DECISIONS.md) · [Regras verificáveis](requirements/BUSINESS_RULES.md)

| ID | Proposta | Resolução aprovada | Regra associada |
| --- | --- | --- | --- |
| DEC021 | PROP-001 | Classificar linhas vazias ou contendo apenas espaços como sem conteúdo. Preservar origem, motivo e contagem exclusiva. Separar dos fatos. | RB-001 |
| DEC022 | PROP-002 | Aplicar oito elegibilidades por finalidade, diagnosticar inválidos, conservar usos possíveis e campos opcionais, sem imputar. | RB-002 |
| DEC023 | PROP-003 | Preservar compra apenas no contrato de origem, documentar indisponibilidade e excluir indicadores de custo, margem ou lucro. | RB-003 |
| DEC024 | PROP-004 | Distinguir vazios, cópias exatas, repetição normalizada, conflito de medidas e divergência descritiva. Manter representante determinístico, registrar a proveniência integral e isolar conflitos. | RB-004 |
| DEC025 | PROP-005 | Identidade técnica por arquivo estável e ordinal do CSV. Chave de negócio por CNPJ, produto, dia e unidade normalizados, com teste em cada execução. | RB-005 |
| DEC026 | PROP-006 | Preservar brutos, normalizar CNPJ/CEP textuais de 14/8 dígitos incluindo zeros, validar formato e DV numérico do CNPJ e proteger exposição. | RB-006 |
| DEC027 | PROP-007 | Resolver por município+UF normalizados, conferir colisões e os dois ramos IBGE, documentar fallback, divergências e data cadastral de 04/12/2026. | RB-007 |
| DEC028 | PROP-008 | Autorizar alias literal SANTANA DO LIVRAMENTO/RS para Sant'Ana do Livramento/RS, código 4317103. Versionar evidência e vigência. Preservar vínculo esquerdo e quatro estados, sem fuzzy automático. | RB-008 |
| DEC029 | PROP-009 | Conservar seis produtos e originais. Separar gasolina comum e aditivada, validar unidade BRL/L ou BRL/m³ e diagnosticar combinações desconhecidas. | RB-009 |
| DEC030 | PROP-010 | Preservar válidos sinalizados por 1,5 × IQR por produto/unidade/semestre. Separar extremos de preços ausentes, não numéricos e não positivos. | RB-010 |
| DEC031 | PROP-011 | Usar SGS 433 nacional e junho/2026. Compor t<k≤T, base 1 e taxas negativas. Preservar nominal, fator e real e diagnosticar lacunas. | RB-011 |
| DEC032 | PROP-012 | Cálculo decimal a 34 dígitos, escala nominal original, escalas candidatas de até 15 casas para fator e 8 para real. Apresentação a 3 casas para preços e 2 para percentuais, ROUND_HALF_UP. | RB-012 |
| DEC033 | PROP-013 | Média principal por observação e complementar de médias municipais com pesos iguais. Informar pesos, observações e municípios, inclusive sobreposição CE–NE–BR. | RB-013 |
| DEC034 | PROP-014 | Média das razões etanol/gasolina comum em pares posto–dia como principal. Razão das médias municipais mensais como complementar. Exigir BRL/L, suporte, cobertura e denominador positivo. | RB-014 |
| DEC035 | PROP-015 | Cinco famílias lógicas cobrem os doze usos da descoberta. Dashboard e infraestrutura adicional estão fora do escopo obrigatório inicial. | RB-015 |
| DEC036 | PROP-016 | Sinalizar baixo suporte com menos de 10 observações (ou pares) OU menos de três postos, conservando grupos, denominadores e reconciliação. | RB-016 |
| DEC037 | PROP-017 | Git para código e metadados autorizados. DVC local gratuito obrigatório para dados. Demonstrar restauração real separada com hashes e documentar limitações de acesso e revisão. | RB-017 |
| DEC038 | PROP-018 | Publicar somente itens revisados e autorizados. Restringir reais, materiais do professor, cadastros e logs até confirmação aplicável. Fixtures públicas sintéticas. | RB-018 |
| DEC039 | PROP-019 | Preservar bandeiras literais e divulgar coletas, postos, cidades, dias e competências observados. Cobertura municipal usa cadastro versionado. Limitar conclusões à amostra. | RB-019 |

## F04 · Autoridade e propostas em 05/12/2026

O proprietário aprovou formalmente a F03 e autorizou somente o desenho do sistema. [Relatório da F04](architecture/F04_SYSTEM_DESIGN_REPORT.md)

| ID | Autoridade e estado | Decisão e limite |
|---|---|---|
| DEC040 | Proprietário · aprovada | Para cópias equivalentes, usar o menor par SHA-256 lexical do snapshot e ordinal numérico. Conflitos de preço continuam isolados segundo DEC024. |
| DEC041 | Proprietário · aprovada | Agregar os valores monetários canônicos persistidos segundo DEC032 e RB-012. |
| DEC042 | F04 · proposta | Pacote Python sequencial, Context e Task tipados, Factory e Strategy com transporte separado de parsing. Detalha DEC020, que continua proposta. |
| DEC043 | F04 · proposta | Lotes de leitura e partições semestrais por data validada, cálculo global por grupo e PyArrow/Parquet para tabelas maiores. |
| DEC044 | F04 · proposta | Versões locais imutáveis com promoção de ponteiro e comparação da versão-base sob trava. |
| DEC045 | F04 · proposta | Um estágio offline DVC chama o orquestrador Python, com saída dedicada e remoto privado local. |
| DEC046 | F04 · proposta | Stack, grupos de dependências, controles e oito incrementos conforme o desenho da F04. |

## Aceite do desenho em 06/12/2026

O proprietário aprovou formalmente a F04 na autorização da F05. As propostas DEC042, DEC043, DEC044, DEC045 e DEC046 passam a aprovadas conforme o desenho da F04. As descrições acima preservam o estado em que foram submetidas. [Desenho aprovado](architecture/F04_SYSTEM_DESIGN_REPORT.md)

## F06.6 · Decisões curriculares em 07/12/2026

O proprietário aprovou individualmente as quatro mudanças abaixo na autorização da remediação final. A distribuição passa de A 131, B 69 e C 8 para A 127, B 73 e C 8, mantendo 208 conteúdos. A aprovação abrange a modalidade de cada competência. O aceite formal da F06.6 segue pendente. [Histórico e evidências](implementation/F06_6_ACADEMIC_DEMONSTRATIONS_REPORT.md)

| Decisão | ID | Modalidade anterior | Modalidade aprovada | Demonstração autorizada |
| --- | --- | --- | --- | --- |
| DEC047 | C-FUN-004 | A | B | Variação mensal de preços sintéticos, com oráculo independente e base zero. |
| DEC048 | C-DAD-060 | A | B | Máscara em identificadores fictícios com re.sub, delimitadores adversos e preservação do texto adjacente. |
| DEC049 | C-OO-021 | A | B | Normalização de localidades sintéticas por compreensão de lista, com ordem, cardinalidade e ausências. |
| DEC050 | C-PAC-010 | A | B | os.getenv e os.environ[] em ambiente isolado, com ausência, padrão e KeyError. |

## F06.6 e F06.7 · Aceite e autorização em 07/12/2026

O proprietário aprovou formalmente a F06.6 com 18 PASS, 198 testes do projeto aprovados, 43 casos acadêmicos verificados e 195 das 208 competências integrais. A matriz preserva o retrato dessa verificação no relatório da fase.

O proprietário autorizou a F06.7 com versionamento Git e commits reais, remoto Git exclusivamente privado local, configuração definitiva do DVC conforme DEC045, versionamento e restauração local dos snapshots e acesso à internet restrito a dependências e hooks necessários. Publicação externa, push para o GitHub e execução remota de workflows seguem sujeitos a autorização posterior.

## F06.7 e F07 · Aceite e autorização em 07/12/2026

O proprietário aprovou a F06.7 com 16 PASS e autorizou o encerramento da F06. A baseline `977a869` tinha árvore limpa, 198 testes de projeto, 43 casos acadêmicos, 92,37830320% de cobertura com ramificações, 204 competências integrais, quatro adiadas, cinco snapshots restaurados e cinco produtos reproduzidos pelo DVC. [Relatório de reprodução](implementation/F06_7_REPRODUCIBILITY_ENGINEERING_REPORT.md)

O proprietário autorizou a F07, com repositório GitHub exclusivamente privado, envio do código e da documentação revisados, execução de GitHub Actions, branch isolada para regressão controlada e commits corretivos. A autorização exclui publicação pública, envio de datasets reais, DVC externo, custos adicionais e abertura da F08. Qualquer conteúdo proibido encontrado no histórico suspende o push. Saneamento destrutivo requer autorização específica.

## F07 e F08 · Aceite e autorização em 07/12/2026

O proprietário aprovou formalmente a F07 com 16 PASS, 0 FAIL e 0 NOT VERIFIED. A CI final aprovou a main privada `db46645` em Windows e Linux, com 92,38% de cobertura combinada. [Relatório F07](quality/F07_QUALITY_ASSURANCE_REPORT.md)

O proprietário autorizou a F08 para auditoria final acadêmica, técnica e de publicação, com correções documentais inequívocas e preparação do plano da F09. A F09, a publicação, o push e novas execuções de CI dependem de autorização posterior. [Relatório F08](quality/F08_FINAL_AUDIT_REPORT.md)

## F08 e F09.1 · Aceite e autorização em 07/12/2026

O proprietário aprovou formalmente a F08 com oito critérios PASS e autorizou exclusivamente a preparação da F09. O destino aprovado é o repositório existente `jopsico/fuel-price-intelligence-pipeline`. A licença MIT foi aprovada exclusivamente para código próprio. Dados reais brutos e derivados permanecem privados. O prazo acadêmico é 10/12/2026. Push, alteração de visibilidade, workflows, submissão e F09.2 dependem de autorização posterior.

Na inspeção inicial da F09.1, o GitHub informou visibilidade PUBLIC, confirmada por consulta anônima. O proprietário esclareceu que fez manualmente a alteração prematura e que restaurou PRIVATE. A revisão confirmou PRIVATE com autenticação e HTTP 404 na consulta anônima. O proprietário autorizou preparar os resumos nacionais inventariados, sujeitos à revisão de direitos, granularidade e contexto. Agregados fora da seleção permanecem pendentes de decisão. [Relatório F09.1](quality/F09_1_PUBLICATION_READINESS_REPORT.md)
