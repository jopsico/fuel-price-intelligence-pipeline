# Requisitos da avaliação individual

Fonte primária local: `Projeto da disciplina.ipynb`, em `references/academic/`. A primeira célula tem índice 0. PRJ 0 identifica a disciplina e o professor Alex Lima. O trabalho avalia a construção individual de um pipeline em Python. A tabela contabiliza 17 obrigações ou focos explícitos verificáveis. Modularização e orientação a objetos, por exemplo, têm evidências próprias. Permissões, exemplos, rubrica e obrigações adicionais são registrados separadamente.

| ID | Natureza | Enunciado em termos verificáveis | Evidência de origem | Verificação futura |
|---|---|---|---|---|
| REQ-001 | Funcional | Construir pipeline de dados em Python | PRJ 1 md | Demonstrar execução em Python. |
| REQ-002 | Estrutural | Modularizar o projeto | PRJ 1 md | Revisar responsabilidades e imports. |
| REQ-003 | Estrutural | Aplicar orientação a objetos | PRJ 1 md | Inspecionar colaboração entre objetos. |
| REQ-004 | Qualidade | Tratar exceções | PRJ 1 md | Induzir falha e conferir o tratamento. |
| REQ-005 | Estrutural | Aplicar decoradores | PRJ 1 md | Verificar efeito em função decorada. |
| REQ-006 | Estrutural | Usar outros padrões de projeto | PRJ 1 md | Justificar o padrão e verificar o comportamento. |
| REQ-007 | Estrutural | Construir pacote Python | PRJ 1 md | Importar o pacote em ambiente limpo. |
| REQ-008 | Operacional | Registrar status e logs em arquivo | PRJ 1 md | Consultar o arquivo após execução de tarefa. |
| REQ-009 | Restrição | Desenvolver o trabalho individualmente | PRJ 5 md | Conferir autoria com o proprietário. |
| REQ-010 | Funcional | Extrair dados | PRJ 5 md | Identificar a origem e o conjunto extraído. |
| REQ-011 | Volume | Extrair no mínimo 10.000 linhas somando todos os arquivos de dados | PRJ 5 md | Somar contagens na extração e conferir o limiar. |
| REQ-012 | Funcional | Transformar dados derivados da extração | PRJ 5 md | Rastrear entrada e saída de uma transformação. |
| REQ-013 | Funcional | Carregar dados derivados da transformação | PRJ 5 md | Conferir destino e origem de uma linha carregada. |
| REQ-014 | Entrega | Submeter via ambiente virtual da disciplina | PRJ 5 md | Conferir comprovante de submissão. |
| REQ-015 | Publicação | Incluir na submissão o link de um repositório público do GitHub | PRJ 5 md | Conferir o link submetido e o acesso público. |
| REQ-016 | Documentação | Incluir instruções do projeto no README | PRJ 5 md | Reproduzir a execução seguindo as instruções. |
| REQ-017 | Prazo | Submeter até 10/12/2026 | PRJ 5 md | Conferir data do comprovante. |

## Avaliação e entrega

| Etapa | Pontos (PRJ 5, Markdown) |
|---|---:|
| Extração | 4 |
| Transformação | 4 |
| Carga | 2 |
| Total | 10 |

A contagem de 10.000 linhas se aplica ao conjunto da extração. O texto exige derivação entre etapas e deixa as regras de transformação, o esquema, o destino físico e as análises a definir. A submissão ocorre pelo ambiente virtual da disciplina, com link do GitHub público e README com instruções. A data é 10 de dezembro de 2026. O texto não informa horário limite.

## Estrutura, exemplos e escolhas permitidas

| ID | Classificação do professor | Indicação | Origem | Tratamento no FPIP |
|---|---|---|---|---|
| GUI-01 | Estrutura sugerida | Adaptar a árvore com src/main.py, task.py, pipeline.py, tasks/{extrair,transformar,carregar}.py e utils/logger.py. | PRJ 2 md, 3 raw | Referência adaptável |
| GUI-02 | Estrutura sugerida | data/{input,stage,output}.csv, logs/execucao.log, README.md e requirements.txt (mesmo vazio) aparecem no exemplo. | PRJ 3 raw | Referência adaptável |
| GUI-03 | Execução e saída esperadas | python src/main.py ilustra execução em terminal e mensagens de início e sucesso para cada tarefa. | PRJ 4 md | Referência adaptável |
| GUI-04 | Exemplo de log | Cada linha ilustrativa contém data/hora, tarefa, OK e duração em segundos. | PRJ 4 md | Referência adaptável |
| OPT-01 | Opcional do professor | dvc.yaml para controle de versão dos dados. | PRJ 3 raw | Obrigatório · DEC007 |
| OPT-02 | Opcional do professor | .pre-commit-config.yaml para hooks de qualidade. | PRJ 3 raw | Obrigatório · DEC007 |
| PER-01 | Permissão | Dados podem ser criados com bibliotecas e distribuídos em arquivos separados. | PRJ 5 md | Permitido pelo professor |
| PER-02 | Permissão | Repositórios e APIs são admitidos, inclusive mais de uma fonte. | PRJ 5 md | Permitido pelo professor |
| PER-03 | Permissão | Formatos podem variar. CSV, Parquet e Feather são exemplos. | PRJ 5 md | Permitido pelo professor |

A árvore da célula raw é introduzida por “Adapte esta estrutura para seu projeto”. O comando de terminal e as linhas de log orientam a demonstração. Os timestamps e durações ilustrativos não são valores de aceite. Testes automatizados não recebem classificação específica de opcional ou obrigatório no enunciado. A obrigatoriedade vem de DEC007. Já DVC e pre-commit estão expressamente marcados como opcionais pelo professor.

## Compromissos do proprietário

| ID | Exigência adicional | Verificação futura |
|---|---|---|
| OWN-01 | Usar dados públicos reais. | Conferir proveniência e termos de uso. |
| OWN-02 | Cobrir integralmente conteúdos ministrados, inclusive opcionais. Decidir demonstrações ambíguas. | Conferir a checklist item a item. |
| OWN-03 | Usar testes automatizados. | Conferir execução reproduzível da suíte. |
| OWN-04 | Produzir portfólio profissional com qualidade, documentação e reprodução. | Reproduzir entrega e revisar documentação. |
| OWN-05 | Avançar incrementalmente com evidências e autorização formal. | Conferir registro de decisão e aceite por fase. |

DEC003 exige cobertura acadêmica mesmo quando um tópico é mencionado brevemente. Os fundamentos, o ETL e a integração contínua com GitHub Actions constam da cobertura do proprietário. Os testes de integração, ponta a ponta e qualidade de dados entram na cobertura de testes automatizados. DVC e pre-commit seguem obrigatórios no FPIP por DEC007. O proprietário aprovou as modalidades A, B e C (DEC015) e a exigência de evidência real de execução (DEC016) em 04/12/2026. As verificações específicas continuam planejadas para as fases de implementação e teste. [Checklist](COURSE_CHECKLIST.md) · [Decisões](DECISIONS.md)

As decisões vigentes sobre fontes, recorte, persistência e idiomas constam em [DECISIONS.md](DECISIONS.md). A atividade A03 81 tem rubrica própria para Moto/recarga (25%), Strategy (35%), Factory (25%) e cenários (15%), com cronômetro extra. Esses pesos pertencem apenas ao exercício.
