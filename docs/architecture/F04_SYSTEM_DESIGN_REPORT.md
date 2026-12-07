# F04 · Relatório de desenho do sistema

**05/12/2026 · READY FOR REVIEW · 29 PASS, 0 FAIL, 0 NOT VERIFIED na verificação documental.** O proprietário aprovou a F03 e autorizou a F04. DEC040 registra o desempate de equivalentes pelo hash e ordinal. DEC041 confirma os valores monetários persistidos como base dos agregados. DEC042–DEC046 são propostas para avaliação do proprietário. A F05 permanece PENDING. [Status](../PROJECT_STATUS.md) · [Decisões](../DECISIONS.md)

## Desenho submetido a revisão

| Assunto | Resultado |
|---|---|
| Arquitetura e pacote | Python local e sequencial. Entradas python -m fpip e fpip run convergem para cli. src/fpip reúne config, core, pipeline, events, errors e subpacotes extract, transform, quality e load. |
| Componentes | Pipeline passa RunContext e resultados de ExtractTask para TransformTask e depois LoadTask. Factory monta estratégia local/HTTP separada dos leitores CSV/ZIP e JSON. Funções puras tratam regras calculáveis. Decoradores de eventos, tempo e tradução de erros têm aplicação funcional. |
| Stack | Python 3.13.2 preferencial, stdlib com Decimal, PyArrow e Requests. Pandas e python-dotenv no grupo didático. Pytest, pytest-cov, Ruff, pre-commit, Setuptools, build, DVC e GitHub Actions no fluxo de engenharia. |
| Dados | Treze contratos físicos propostos. Parquet para fatos e intermediários, CSV para três produtos agregados e JSON para qualidade e manifestos. Calcular com 34 dígitos, armazenar fator a 15 casas e real a oito. Validar os valores canônicos reimportados antes de promover. |
| Processamento | Lotes de entrada, partições pelo semestre real da coleta e índices completos entre lotes. Histogramas ou valores integrais do grupo sustentam os quartis. A cardinalidade N:1 e a identidade das origens devem reconciliar nas duas junções. |
| Reprodução | Um estágio dvc.yaml offline invoca o ETL Python. Git versiona metadados e dvc.lock. Push autorizado para remoto local privado e pull em outro diretório devem demonstrar recuperação por SHA-256. |
| Testes | Suíte sintética offline, regressão real local vinculada ao manifesto, build e CLI instalada, bloqueio isolado por lint e por pytest e CI pública sintética. 63 critérios práticos mapeados e 27 diagnósticos com destino verificável. |
| Ensino | Revisão individual de 131 itens A, 69 B e oito C. A implementa comportamentos no projeto, B agrupa exercícios executáveis e C exige exemplos e revisão técnica. Os 239 IDs acadêmicos conservam o estado de comprovação PENDING. |
| Implementação | F06.0 infraestrutura, .1 extração, .2 normalização, .3 integração, .4 indicadores, .5 carga, .6 demonstrações e .7 reprodução e controles. Testes acompanham cada incremento. |

## Conferência e riscos

A leitura das tabelas normativas confirmou 28 PASS documentais na F03, 32 RF, 19 RNF, 19 RB, 13 CD, cinco DP, 63 TA e 27 DQ. As 19 PROP têm resolução nas DEC021–DEC039. Há 48 MUST, um SHOULD, um COULD e uma exclusão. A comparação por ID, modalidade e oráculo preserva os 208 conteúdos e os 239 IDs acadêmicos. O desenho não identificou contradição material que impeça o planejamento. A comprovação prática continua reservada às fases autorizadas.

As rodas binárias do Arrow, NumPy e ferramentas transitivas, o custo de objetos decimais e strings, a persistência segura em Windows e o tamanho dos índices globais precisam de ensaio. Compatibilidade operacional da stack, ETL em até 900 s e 8 GiB, restauração DVC e execução de CI continuam **NOT VERIFIED**. Também persistem as limitações de licença, acesso HTTP automatizado à ANP e vigência territorial histórica. A escolha de manter Pandas no grupo acadêmico reduz as dependências do ETL. A aprovação definitiva da stack, dos schemas, do particionamento, da promoção local e do estágio DVC cabe ao proprietário.

## Matriz de verificação documental

| ID | Critério e evidência no desenho | Resultado |
| --- | --- | --- |
| AC01 | Aceite da F03 — status e autorização de 05/12/2026 | PASS |
| AC02 | Baseline — inventários RF/RNF/RB/CD/DP/TA/DQ e prioridades conferidos | PASS |
| AC03 | Arquitetura — fluxo local Python e diagrama | PASS |
| AC04 | Responsabilidades — fronteiras de transportes, leitores, transformação e carga | PASS |
| AC05 | Pacote — árvore src/fpip, API e entry points | PASS |
| AC06 | ETL — passagem obrigatória dos dois resultados tipados | PASS |
| AC07 | Orquestração — estados, diagnósticos, interrupção e falha fatal | PASS |
| AC08 | Strategy e Factory — transporte escolhido por modo e parser pelo contrato | PASS |
| AC09 | Decoradores — oito famílias, composição, argumentos e testes | PASS |
| AC10 | Stack — papel, grupo, compatibilidade esperada, riscos e fixação | PASS |
| AC11 | Schemas — 13 linhas de contratos com mapeamento de tipos | PASS |
| AC12 | Precisão — Decimal 34 e escala física distinta da apresentação | PASS |
| AC13 | Processamento — lotes, grupos completos e unicidade entre arquivos | PASS |
| AC14 | Geografia — dimensão, fallback, alias restrito e cardinalidade | PASS |
| AC15 | Economia — SGS 433 pela competência e cadeia (t,T] | PASS |
| AC16 | Qualidade — elegibilidade, conflitos e inventário de 27 DQ | PASS |
| AC17 | Produtos — cinco famílias com entradas, grão, formato e aceite | PASS |
| AC18 | CLI — run local, acquire explícito e precedência | PASS |
| AC19 | Operação — hierarquia de erros, logs e encerramento | PASS |
| AC20 | Promoção — staging, manifesto, ponteiro e concorrência | PASS |
| AC21 | Reprodução — DVC offline e restauração separada planejados | PASS |
| AC22 | Aceite prático — 63 TA com suíte ou inspeção | PASS |
| AC23 | Qualidade de engenharia — build, Ruff, pre-commit, pytest e CI | PASS |
| AC24 | Cobertura curricular — 208 IDs com destino e verificação | PASS |
| AC25 | Matriz acadêmica — 239 IDs preservados | PASS |
| AC26 | Implementação — oito incrementos com dependências e evidências | PASS |
| AC27 | Preparação — verificações F05 definidas | PASS |
| AC28 | Escopo — apenas documentação e referências arquiteturais | PASS |
| AC29 | Relatório — síntese, riscos e encaminhamento abaixo | PASS |

## Entregáveis e entrada da F05

Seis arquivos de desenho foram criados: [arquitetura](SYSTEM_ARCHITECTURE.md), [componentes](COMPONENT_DESIGN.md), [contratos físicos](PHYSICAL_DATA_CONTRACTS.md), [testes e reprodução](TEST_AND_REPRODUCIBILITY_DESIGN.md), [incrementos e alocação curricular](IMPLEMENTATION_PLAN.md) e este relatório. As atualizações de navegação e governança estão no [README](../../README.md), no [status](../PROJECT_STATUS.md), no [roadmap](../ROADMAP.md), nas [decisões](../DECISIONS.md) e nas matrizes [acadêmica](../TRACEABILITY_MATRIX.md) e [de requisitos](../requirements/REQUIREMENTS_TRACEABILITY_MATRIX.md).

Após aceite e autorização, a F05 deve confirmar o interpretador e Git ignore nativos, resolver e fixar os grupos em ambientes isolados, provar o round-trip Decimal/Arrow no Windows e conferir wheel/CLI limpa, travas e acesso ao remoto DVC. Registrar versões, comandos e falhas. As medições de desempenho integral dependem do ETL implementado na F06.

A conferência local com PowerShell e Node comparou os conjuntos de IDs CD, TA, DQ e curriculares aos documentos da F03 e verificou os 29 resultados documentais. Foram resolvidos 57 links locais nos seis documentos de arquitetura e nos seis documentos atualizados. A inspeção final confirmou a ausência das árvores de produção, ambiente virtual, Git e DVC.
