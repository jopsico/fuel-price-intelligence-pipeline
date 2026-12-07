# Plano de implementação e evidência acadêmica

O prazo da disciplina é 10/12/2026. A prioridade é colocar uma fatia vertical sintética em execução, depois substituí-la pelos contratos completos e regressões locais. Os incrementos abaixo dependem de aprovações das fases e do ambiente F05. Cada incremento inclui seus testes. As datas propostas orientam a ordem de trabalho e dependem do aceite do proprietário.

| Incremento e janela indicativa | Dependência, objetivo e componentes | Requisitos e competências representativas | Teste, aceite e evidência | Risco a controlar |
|---|---|---|---|---|
| F06.0 · infraestrutura, 06/12 | Após F05. CLI, config, Task, Pipeline, erros, eventos e passagem tipada de resultados. | RF-022–025, C-OO-001, C-MOD-008 | TA-022–025. Uma entrada sintética registra sequência, tempos, sucesso e falha sem promover parcial. Guardar log. | Acoplamento entre IO e cálculo. |
| F06.1 · extração, 06/12 | Após .0. Transporte, fábrica, readers, SHA-256, schema e origem. | RF-001–005, C-DAD-054/055, C-OO-032 | TA-001–005/052/053. Manifesto e totais obtidos lendo os arquivos. Falha com cópia alterada. | ZIP inválido e indisponibilidade HTTP. |
| F06.2 · normalização, 07/12 | Após .1. normalize, eligibility e reconciliação por origem. | RF-005–009/012/013, C-FUN-005, C-QA-033 | TA-006–009/012/013/056/057/062. Guardar contagens, representantes e oráculos nos dois tamanhos de lote. | Conflito entre lotes e dupla rejeição. |
| F06.3 · integração, 07/12 | Após .2. Dimensões, alias, busca à esquerda e Decimal. | RF-010/011/014–016, C-DAD-029, C-QA-031 | TA-010/011/014–016/054/055. Reconciliar ordinais, estados geográficos e fatores. | Colisão ou perda de casas decimais. |
| F06.4 · produtos, 08/12 | Após .3. indicators e reconcile com históricos canônicos, cinco resultados transformados. | RF-017–020, C-FUN-004, C-OO-020 | TA-017–020/058/059/061. Comparar agregados e pares a cálculo independente. | Denominadores diferentes e quantis parciais. |
| F06.5 · carga integral, 08/12 | Após .4. Schemas, publisher, commit local, manifesto e CLI fim a fim. | RF-021/023/024, RNF-013/014/018, C-QA-032 | TA-021/023/045/046/060/063. Cinco saídas reabertas, hash, pico RSS e duração real. | Falha parcial ou excesso de memória. |
| F06.6 · demonstrações, 09/12 | Ambiente B disponível. Exercícios por grupo abaixo, evidência específica por célula, revisão C. Pode preparar fixtures após .0. | RF-027, DEC015/016 e os 208 IDs abaixo | TA-027. Executar B e confrontar A/C com evidências reais. Guardar comando, versão, esperado e observado por ID. | Explicações sem execução nos itens práticos. |
| F06.7 · reprodução e controles, 09/12 | Após .5 e ambiente F05. DVC, build, hooks e CI sintética. Integrar evidências de .6 antes da entrega. | RF-026/028/029, RNF-001/007/017/019, C-PRJ-001 | TA-026/028/029/033/039/049/051. Restaurar, reinstalar, verificar hashes e comprovar bloqueios e execução remota quando autorizada. | Build transitivo, licença e acesso ao remoto. |

Reservar o período restante até 10/12 para QA, auditoria e submissão sob autorização própria. SHOULD e COULD cedem prioridade aos 48 MUST e à prova individual das competências.

## Preparação da F05

Confirmar o interpretador do terminal integrado, criar ambiente isolado na fase autorizada, resolver grupos e registrar versões. Testar wheels Windows e CI, Decimal/Arrow com zeros, nulos e empates, build limpo e ferramentas didáticas. Conferir .gitignore com Git nativo, instalar hooks no ambiente de desenvolvimento, verificar remoto DVC local fora da árvore e ensaiar restauração sintética em pasta separada. Confirmar orçamento de disco incluindo hashes, intermediários e versões completas. A entrada de implementação depende de resultados observados dessas verificações e das autorizações de fase.

## Auditoria individual das modalidades

A tabela associa cada ID ao componente funcional A, ao grupo executável B (sob examples/) ou ao objeto de revisão C. O oráculo individual complementa a célula e o registro esperado no plano aprovado. Todos continuam PENDING. Os oito C tratam de conceitos de DW/data mart, princípios de legibilidade e evidências de revisão. Separação de responsabilidades é verificada por revisão das dependências e pelo teste funcional de substituição de leitor da modalidade A. A revisão de código exige trecho e alteração rastreados. Nenhum comportamento obrigatório depende somente de exposição teórica. [Plano por célula](../requirements/ACADEMIC_DEMONSTRATION_PLAN.md)

| ID | Conteúdo | Modo | Componente, demonstração ou revisão | Verificação futura |
| --- | --- | --- | --- | --- |
| C-FUN-001 | Tipos de dados | A | extract.readers | Executar casos com tipos numéricos, textuais e coleções e registrar seus tipos e saídas. |
| C-FUN-002 | Slicing de strings | A | transform.normalize | Executar fatiamento com início e fim definidos, índices negativos e entrada curta. |
| C-FUN-003 | Entrada e saída | A | extract.readers | Executar tarefa com entrada conhecida e comparar o registro de entrada e a saída gerada. |
| C-FUN-004 | Operações | B | `examples/academic/test_dados.py::test_variacao_mensal_de_precos` · DEC047 | Executar cálculo de variação e comparar com valor de referência. |
| C-FUN-005 | Condicionais | A | transform.normalize | Executar os ramos de aceitação e rejeição com registros controlados. |
| C-FUN-006 | Laços | A | extract.readers | Executar laços com zero, um e vários registros e comparar contagens. |
| C-FUN-007 | Listas | A | extract.readers | Executar acumulação de linhas e comparar ordem e quantidade. |
| C-FUN-008 | Dicionários | A | extract.readers | Consultar chaves presentes e ausentes e registrar o comportamento. |
| C-FUN-009 | Ajuda interativa | B | academic/funcoes | Executar help() para uma função do projeto e registrar a documentação exibida. |
| C-FUN-010 | Inspeção de tipo | A | extract.readers | Executar type() em entradas com tipos distintos e comparar com os tipos previstos. |
| C-FUN-011 | Comprimento | A | extract.readers | Executar len() para coleções vazias e populadas e comparar as contagens. |
| C-DAD-001 | ETL | A | pipeline / core.Task | Executar extração, transformação e carga em sequência. Conferir contagens e rastrear uma linha da entrada à saída. |
| C-DAD-002 | Data warehouse | C | nota sobre DW e os cinco produtos | Identificar a finalidade de um DW no contexto. |
| C-DAD-003 | Data mart | C | nota sobre DW e os cinco produtos | Distinguir um recorte temático do acervo integral. |
| C-DAD-004 | PEP 8 | A | qualidade do pacote / Ruff | Executar lint sobre uma violação de estilo e sua correção, conservando diagnóstico e retorno. |
| C-DAD-005 | PEP 20 | C | revisão de legibilidade com trecho e diff | Revisar um exemplo no código. |
| C-DAD-006 | PEP 257 e docstrings | A | pipeline / core.Task | Comparar contrato e comportamento. |
| C-DAD-007 | Nomenclatura | C | revisão de legibilidade com trecho e diff | Revisar ambiguidades no glossário. |
| C-DAD-008 | Type hints | A | pipeline / core.Task | Confrontar anotação da transformação com duas entradas e com a inspeção de assinatura. |
| C-DAD-009 | DRY | C | revisão de legibilidade com trecho e diff | Revisar chamadas à mesma regra. |
| C-DAD-010 | KISS | C | revisão de legibilidade com trecho e diff | Revisar justificativa e limites. |
| C-DAD-011 | Geradores | A | extract.readers | Consumir parcialmente um iterador. |
| C-DAD-012 | Black | B | academic/git_ferramentas | Rodar Black em modo de verificação e Ruff format em cópia isolada, antes e depois da formatação. Comparar arquivos e códigos de retorno. |
| C-DAD-013 | Segurança de credenciais | A | events / instrumentação | Verificar logs com segredo fictício. |
| C-DAD-014 | Validação de entradas | A | transform.normalize | Comparar entrada válida e inválida. |
| C-DAD-015 | Uso inseguro de eval | A | transform.normalize | Fornecer texto sintético que parece expressão no campo preço. Confirmar rejeição e ausência de avaliação. |
| C-DAD-016 | Medição antes de otimizar | A | events / instrumentação | Repetir medida com a mesma amostra. |
| C-DAD-017 | Imutabilidade e efeitos colaterais | A | transform.normalize | Comparar entrada antes e depois. |
| C-DAD-018 | Defaults mutáveis | A | pipeline / core.Task | Comparar duas chamadas independentes. |
| C-DAD-019 | enumerate | A | extract.readers | Validar índice reportado. |
| C-DAD-020 | zip | A | extract.readers | Verificar associação em amostra conhecida. |
| C-DAD-021 | Desempacotamento | A | extract.readers | Verificar campos atribuídos. |
| C-DAD-022 | Commits pequenos e descritivos | A | Git e revisão de entrega | Inspecionar dois commits de um exercício autorizado e conferir escopo pelo diff e mensagem. |
| C-DAD-023 | Documentação de uso | A | Git e revisão de entrega | Seguir instruções em ambiente limpo. |
| C-DAD-024 | Observer | B | academic/oo_padroes | Executar sujeito com dois observadores e depois com um removido. Conferir lista de eventos recebidos e o efeito de uma notificação. |
| C-DAD-025 | Separação de responsabilidades | C | revisão das fronteiras do ETL e teste de substituição | Revisar dependências entre etapas. |
| C-DAD-026 | Revisão de código | C | revisão de legibilidade com trecho e diff | Vincular observação a uma mudança. |
| C-DAD-027 | CI com GitHub Actions | A | pytest / pre-commit / CI | Executar de fato um workflow do GitHub Actions com lint e testes. Guardar ID ou URL da execução e conferir status e logs das etapas. |
| C-DAD-028 | Definição e retorno de funções | A | transform.indicators / inflation | Comparar cálculo com resultado conhecido. |
| C-DAD-029 | Conversão de tipos | A | transform.normalize | Verificar entrada conversível e inválida. |
| C-DAD-030 | Iteração e reconstrução de strings | A | transform.normalize | Conferir texto vazio e acentuado. |
| C-DAD-031 | Argumentos posicionais | A | transform.indicators / inflation | Chamar com valor posicional. |
| C-DAD-032 | Argumentos nomeados | A | transform.indicators / inflation | Conferir resultado com opção explícita. |
| C-DAD-033 | Argumentos padrão | A | transform.indicators / inflation | Omitir e fornecer o argumento. |
| C-DAD-034 | Argumentos posicionais variáveis | B | academic/funcoes | Comparar zero e múltiplos argumentos. |
| C-DAD-035 | Argumentos nomeados variáveis | B | academic/funcoes | Conferir chaves recebidas. |
| C-DAD-036 | Somente posicionais | B | academic/funcoes | Tentar passagem indevida por nome. |
| C-DAD-037 | Somente nomeados | B | academic/funcoes | Verificar rejeição da forma posicional. |
| C-DAD-038 | Visões de dicionários | B | academic/funcoes | Comparar chaves, pares e valores. |
| C-DAD-039 | Escopo local e global | B | academic/funcoes | Verificar resultado e valor externo intacto. |
| C-DAD-040 | Funções aninhadas e escopo envolvente | B | academic/funcoes | Executar com dois contextos independentes. |
| C-DAD-041 | API e leitura JSON com pandas | B | academic/arquivos_regex | Conferir campos e número de linhas da resposta. |
| C-DAD-042 | Seleção de colunas em DataFrame | B | academic/arquivos_regex | Conferir colunas resultantes. |
| C-DAD-043 | Visualização com plot | B | academic/arquivos_regex | Comparar eixos e coluna de origem. |
| C-DAD-044 | pathlib | A | extract.readers | Resolver caminhos relativos com espaços em dois diretórios de teste e abrir a entrada esperada. |
| C-DAD-045 | Inspeção de diretórios | A | extract.readers | Conferir listagem de diretório de exemplo. |
| C-DAD-046 | Criação idempotente de diretório | A | config / load.publish | Repetir a operação sobre o mesmo caminho. |
| C-DAD-047 | Existência e remoção de diretório | B | academic/arquivos_regex | Validar caminho existente e ausente. |
| C-DAD-048 | Ambiente do processo | A | config / load.publish | Verificar variável ausente e presente. |
| C-DAD-049 | Inspeção de dependência com pip | B | academic/pacotes_kernel | Consultar metadados em ambiente aprovado. |
| C-DAD-050 | Carregamento de .env | B | academic/arquivos_regex | Verificar carregamento com valores fictícios. |
| C-DAD-051 | Arquivos TXT e modos de abertura | A | events / instrumentação | Conferir conteúdo e efeito de sobrescrita. |
| C-DAD-052 | Gerenciamento de recursos | A | extract.readers | Verificar fechamento também em falha. |
| C-DAD-053 | Anexação em arquivo | A | events / instrumentação | Registrar duas mensagens e verificar ambas. |
| C-DAD-054 | Arquivos CSV | A | extract.readers | Conferir separador e linhas. |
| C-DAD-055 | Dados JSON | A | extract.readers | Validar estrutura de amostra. |
| C-DAD-056 | Configuração de logging | A | events / instrumentação | Conferir formato de uma entrada. |
| C-DAD-057 | Níveis de log | A | events / instrumentação | Emitir DEBUG, INFO, WARNING e ERROR. Conferir nível e mensagem de cada evento e repetir no limiar INFO para verificar o filtro. |
| C-DAD-058 | Regex e findall | B | academic/arquivos_regex | Executar findall com classes de caracteres e quantificadores, incluindo sequências sem correspondência. Comparar os tokens esperados. |
| C-DAD-059 | Regex search e limites de match | B | academic/arquivos_regex | Conferir limites start e end de correspondências, limites de palavra e cenário sem correspondência. |
| C-DAD-060 | Substituição com re.sub | B | `examples/academic/test_dados.py::test_mascara_identificador_com_re_sub` · DEC048 | Comparar substituição de pontos literais escapados com casos adversos que contêm outros separadores. |
| C-DAD-061 | Validação com re.match | A | transform.normalize | Testar raw strings, início e fim da entrada e escapes de caracteres literais, com entradas válidas e inválidas. |
| C-DAD-062 | Extração de endereço | B | academic/arquivos_regex | Conferir cada lista com registros de referência. |
| C-DAD-063 | Normalização de caixa | A | transform.normalize | Conferir espaços e maiúsculas. |
| C-DAD-064 | Sintaxe de expressões regulares | B | academic/arquivos_regex | Executar padrões com classes de dígito, palavra e espaço e suas negações. Conferir intervalos, quantificadores, limites, ponto literal escapado e equivalência entre raw string e string com barras duplicadas. |
| C-DAD-065 | Extração de CEP | B | academic/arquivos_regex | Comparar oito dígitos com referência manual. |
| C-DAD-066 | Extração de rua | B | academic/arquivos_regex | Comparar nomes simples e compostos. |
| C-DAD-067 | Extração de nome pessoal | B | academic/arquivos_regex | Conferir nome antes do início do endereço. |
| C-DAD-068 | Extração de rua, cidade e estado | B | academic/arquivos_regex | Conferir resultado com referência por campo. |
| C-OO-001 | Paradigma orientado a objetos | A | pipeline / core.Task | Criar dois objetos em estados distintos e executar a operação pública. Conferir efeitos e isolamento. |
| C-OO-002 | Classe | A | pipeline / core.Task | Instanciar uma tarefa sintética, executar o contrato e verificar o estado e o resultado previstos. |
| C-OO-003 | Objeto e identidade | A | pipeline / core.Task | Comparar identidade de duas instâncias. |
| C-OO-004 | Atributos e mutação | A | pipeline / core.Task | Verificar estado após alteração. |
| C-OO-005 | Métodos de instância | A | pipeline / core.Task | Conferir retorno da operação pública. |
| C-OO-006 | Construtor | A | pipeline / core.Task | Verificar estado inicial. |
| C-OO-007 | Encapsulamento e name mangling | B | academic/oo_padroes | Exercitar interface pública e inspecionar nomes. |
| C-OO-008 | Magia de tempo do Jupyter | B | academic/pacotes_kernel | Executar a magia ensinada em kernel isolado com uma operação controlada e registrar saída de CPU e tempo de parede. |
| C-OO-009 | Herança | B | academic/oo_padroes | Verificar contrato herdado. |
| C-OO-010 | Polimorfismo e sobrescrita | A | pipeline / core.Task | Rodar o mesmo contrato para dois tipos. |
| C-OO-011 | Delegação via super | B | academic/oo_padroes | Verificar dados de base e especialização. |
| C-OO-012 | Abstração com ABC | A | pipeline / core.Task | Verificar instanciação apenas de concretos completos. |
| C-OO-013 | Método abstrato | A | pipeline / core.Task | Verificar subclasse sem implementação. |
| C-OO-014 | Sistema de pagamentos | B | academic/oo_padroes | Rodar todos os subtipos do exercício com os mesmos argumentos e comparar resultados ou falhas contratuais. |
| C-OO-015 | Exceções por tipo | A | errors / pipeline | Conferir tipo e tratamento. |
| C-OO-016 | try/except/finally | A | errors / pipeline | Verificar finalização no sucesso e na falha. |
| C-OO-017 | Exceções personalizadas | A | errors / pipeline | Conferir classe e mensagem. |
| C-OO-018 | Lançamento e propagação | A | errors / pipeline | Verificar propagação ao chamador. |
| C-OO-019 | Composição | A | pipeline / core.Task | Conferir resultado com duas tarefas. |
| C-OO-020 | Expressão geradora e agregação | A | transform.indicators / inflation | Comparar a soma com resultado manual. |
| C-OO-021 | Compreensão de listas | B | `examples/academic/test_dados.py::test_compreensao_de_localidades` · DEC049 | Comparar lista de entrada e saída. |
| C-OO-022 | SRP | A | pipeline / core.Task | Executar cálculo com dados já lidos e trocar somente o leitor. Conferir valor e ausência de dependência de I/O no cálculo. |
| C-OO-023 | OCP | A | extract.transport / factory | Verificar extensão sem mudança no consumidor. |
| C-OO-024 | LSP | A | pipeline / core.Task | Repetir testes de contrato para cada subtipo. |
| C-OO-025 | ISP | A | pipeline / core.Task | Executar consumidor de leitura com um provedor que expõe apenas leitura e testar um consumidor de escrita separadamente. |
| C-OO-026 | DIP | A | pipeline / core.Task | Substituir origem por amostra local. |
| C-OO-027 | Padrão Decorator | A | events / instrumentação | Executar a função com e sem o decorador. Comparar retorno e comportamento adicional no sucesso e a propagação ou tratamento previsto em falha. |
| C-OO-028 | Wrappers e encaminhamento | A | events / instrumentação | Encaminhar argumentos posicionais e nomeados. Conferir retorno no sucesso e exceção conforme o contrato. |
| C-OO-029 | Decorador de logging | A | events / instrumentação | Conferir evento e retorno no sucesso e registro de falha conforme contrato. Usar argumentos fictícios e verificar que valores sensíveis ficam fora do log. |
| C-OO-030 | Decorador de exceções | A | events / instrumentação | Conferir retorno no sucesso, tratamento da exceção prevista e propagação de exceção fora do contrato. |
| C-OO-031 | Decorador de cache | B | academic/decoradores | Contar chamadas reais para ausência e acerto por chave. Limpar o cache, confirmar recomputação e verificar acertos e acesso à limpeza após composição. |
| C-OO-032 | Strategy | A | extract.transport / factory | Verificar troca em execução. |
| C-OO-033 | Hierarquia de exceções | A | errors / pipeline | Capturar subclasse pelo tipo base. |
| C-OO-034 | Mixin | B | academic/oo_padroes | Verificar evento emitido por gestor concreto. |
| C-OO-035 | Herança múltipla | B | academic/oo_padroes | Verificar acesso ao mixin e obrigação abstrata. |
| C-OO-036 | Timestamp formatado | A | events / instrumentação | Verificar formato de horário. |
| C-OO-037 | try/except/else | A | errors / pipeline | Comparar evento de sucesso e erro. |
| C-OO-038 | Delivery Pro | B | academic/oo_padroes | Exercitar carga válida e acima do limite. |
| C-OO-039 | Delivery Pro 2.0 | B | academic/oo_padroes | Validar casos de seleção, falha e recuperação. |
| C-OO-040 | Factory simples | A | extract.transport / factory | Testar tipo conhecido e desconhecido. |
| C-OO-041 | Medição com decorador | A | events / instrumentação | Conferir retorno e duração registrada. |
| C-OO-042 | Extensão da hierarquia e recarga | B | academic/oo_padroes | Verificar capacidade e estado após recuperação. |
| C-OO-043 | Escolha entre estratégias | B | academic/oo_padroes | Testar preferência e fallback. |
| C-OO-044 | Cenários de aceitação de Delivery Pro | B | academic/oo_padroes | Executar os cinco cenários identificados na célula de Delivery Pro e conferir sucesso ou classe de falha em cada caso. |
| C-MOD-001 | Módulos | A | empacotamento / API instalada | Importar e chamar operação em exemplo. |
| C-MOD-002 | Pacotes regulares e submódulos | A | empacotamento / API instalada | Importar submódulo pelo nome completo. |
| C-MOD-003 | Namespace packages | B | academic/pacotes_kernel | Importar um namespace package de duas raízes temporárias e comparar sua resolução com pacote regular. |
| C-MOD-004 | Distribuição instalável | A | empacotamento / API instalada | Conferir nomes nos metadados e na importação. |
| C-MOD-005 | Importações e aliases | A | empacotamento / API instalada | Comparar acesso qualificado e alias. |
| C-MOD-006 | Cache de importação | B | academic/pacotes_kernel | Importar duas vezes no mesmo processo. |
| C-MOD-007 | Busca de módulos | B | academic/pacotes_kernel | Comparar resolução dentro e fora da raiz. |
| C-MOD-008 | Guarda __main__ | A | empacotamento / API instalada | Executar o módulo diretamente e importá-lo em processo separado. Comparar os efeitos observáveis da guarda __main__. |
| C-MOD-009 | Logging no consumidor | A | events / instrumentação | Comparar logging antes e depois do import. |
| C-MOD-010 | Decorador temporizador | A | events / instrumentação | Verificar medida com relógio controlado e retorno preservado. Em falha, conferir exceção e evento conforme o contrato. |
| C-MOD-011 | Decorador retry | B | academic/decoradores | Simular falhas transitórias com sucesso posterior e esgotamento. Conferir intervalo, contagem, última exceção e erro fora da política de repetição. |
| C-MOD-012 | Decoradores parametrizados | B | academic/decoradores | Rodar duas configurações do decorador parametrizado e conferir contagem e intervalo das tentativas. |
| C-MOD-013 | Decorador limitador de chamadas | B | academic/decoradores | Simular relógio monotônico. Verificar frequência até o limite, bloqueio sem chamada e liberação na fronteira e após a janela. |
| C-MOD-014 | Decorador timeout | B | academic/decoradores | Sincronizar uma tarefa rápida e outra bloqueada. Conferir retorno ou limite de espera e observar separadamente se a tarefa segue ativa ou foi efetivamente cancelada. |
| C-MOD-015 | Preservação de metadados | A | events / instrumentação | Comparar nome, docstring e vínculo com a função original antes e depois de aplicar wrappers e após a composição. |
| C-MOD-016 | Inicialização de pacote | A | empacotamento / API instalada | Repetir importação em processo novo. |
| C-MOD-017 | Interface pública e reexportação | A | empacotamento / API instalada | Importar pelos nomes públicos e conferir reexportação e __all__ em processo independente. |
| C-MOD-018 | Importação relativa e absoluta | A | empacotamento / API instalada | Verificar as duas formas em pacote instalado. |
| C-MOD-019 | __all__ | A | empacotamento / API instalada | Comparar nomes incluídos e excluídos. |
| C-MOD-020 | Versão do pacote | A | empacotamento / API instalada | Comparar versão do pacote e metadados. |
| C-MOD-021 | Colisão entre nome de função e submódulo | B | academic/pacotes_kernel | Verificar tipo do objeto importado. |
| C-MOD-022 | Composição e ordem de decoradores | B | academic/decoradores | Executar decoradores empilhados, registrar ordem de entrada e retorno e conferir metadados e contrato de limpar_cache. |
| C-MOD-023 | pyproject.toml | A | empacotamento / API instalada | Inspecionar metadados gerados. |
| C-MOD-024 | Setuptools | A | empacotamento / API instalada | Inspecionar conteúdo do artefato. |
| C-MOD-025 | Dependências de build e runtime | A | empacotamento / API instalada | Conferir cada lista no ambiente limpo. |
| C-MOD-026 | Instalação editável | B | academic/pacotes_kernel | Editar amostra e observar efeito sem reinstalar. |
| C-MOD-027 | Instalação comum | A | empacotamento / API instalada | Importar em outro diretório. |
| C-MOD-028 | Inspeção e remoção de pacote | B | academic/pacotes_kernel | Verificar metadados antes e depois. |
| C-MOD-029 | Consumo no Jupyter | B | academic/pacotes_kernel | Usar a distribuição instalada fora da raiz e no kernel selecionado. Conferir caminho de origem, versão e resultado de chamada. |
| C-MOD-030 | Wheel | A | empacotamento / API instalada | Instalar wheel em ambiente de teste. |
| C-MOD-031 | Distribuição fonte | B | academic/pacotes_kernel | Construir sdist, inspecionar constituintes e instalar uma cópia em ambiente limpo para executar import. |
| C-MOD-032 | Diagnóstico de imports | B | academic/pacotes_kernel | Reproduzir um conflito em exemplo isolado. |
| C-MOD-033 | Decorador de maiúsculas | B | academic/decoradores | Verificar retorno em caixa alta e exportação. |
| C-PAC-001 | Empacotamento de classes | A | empacotamento / API instalada | Importar e aplicar duas regras distintas. |
| C-PAC-002 | Pacote de funções e classes | A | empacotamento / API instalada | Verificar os três caminhos de importação. |
| C-PAC-003 | Filtragem de importação estrela | B | academic/pacotes_kernel | Comparar acesso qualificado com importação estrela. |
| C-PAC-004 | Localização com __file__ | B | academic/pacotes_kernel | Verificar localização fora do diretório atual. |
| C-PAC-005 | Busca em __path__ | B | academic/pacotes_kernel | Conferir o atributo de um pacote real. |
| C-PAC-006 | Contexto de __package__ | B | academic/pacotes_kernel | Observar nome no módulo importado. |
| C-PAC-007 | Introspecção de atributos | B | academic/pacotes_kernel | Comparar atributo presente e ausente. |
| C-PAC-008 | Configurações centralizadas | A | config / load.publish | Verificar leitura pelo consumidor. |
| C-PAC-009 | Configuração dotenv por ambiente | B | academic/arquivos_regex | Verificar carregamento de chave fictícia. |
| C-PAC-010 | Chave de ambiente ausente | B | `examples/academic/test_dados.py::test_chave_de_ambiente_ausente` · DEC050 | Testar as duas leituras sem variável. |
| C-QA-001 | Git distribuído | A | Git e revisão de entrega | Criar histórico local autorizado e clonar em diretório isolado. Confirmar as revisões sem acesso à rede. |
| C-QA-002 | GitHub e remoto | A | Git e revisão de entrega | Conferir URL e conteúdo da entrega. |
| C-QA-003 | Working tree | A | Git e revisão de entrega | Comparar diff antes e depois de editar. |
| C-QA-004 | Stage e snapshot | B | academic/git_ferramentas | Comparar diff e diff --staged após nova edição. |
| C-QA-005 | Fetch e pull | B | academic/git_ferramentas | Em dois clones sintéticos observar branch após fetch e após pull, conferindo as revisões esperadas. |
| C-QA-006 | Inicialização e clone Git | A | Git e revisão de entrega | Conferir branch e histórico após setup. |
| C-QA-007 | Status, diff e histórico | A | Git e revisão de entrega | Conferir resumo, patch e histórico. |
| C-QA-008 | Retirada do stage | B | academic/git_ferramentas | Conferir índice e cópia de trabalho. |
| C-QA-009 | Commit e identidade local | A | Git e revisão de entrega | Inspecionar autor e mensagem. |
| C-QA-010 | Remoto e push | A | Git e revisão de entrega | Verificar referência publicada quando autorizada. |
| C-QA-011 | Ambiente virtual | A | empacotamento / API instalada | Conferir interpretador da venv. |
| C-QA-012 | Regras de ignore | A | Git e revisão de entrega | Verificar inclusão e exclusão de exemplos. |
| C-QA-013 | isort | B | academic/git_ferramentas | Rodar isort em modo check em imports fora e dentro de ordem e comparar diagnóstico com regra I do Ruff. |
| C-QA-014 | Flake8 | B | academic/git_ferramentas | Rodar Flake8 em fixture com import sem uso, corrigir e conferir a alteração no diagnóstico. |
| C-QA-015 | Pylint | B | academic/git_ferramentas | Executar Pylint numa função sintética com nome inadequado e conferir a mensagem antes/depois da correção. |
| C-QA-016 | Mypy | B | academic/git_ferramentas | Executar Mypy em chamada de tipo incompatível e em chamada corrigida. Comparar diagnóstico e código de saída. |
| C-QA-017 | Bandit | B | academic/git_ferramentas | Rodar Bandit em fixture didática inerte com padrão sinalizável e em alternativa segura. Comparar os diagnósticos. |
| C-QA-018 | Ruff lint | A | qualidade do pacote / Ruff | Comparar diagnóstico antes e depois. |
| C-QA-019 | Ruff format | A | qualidade do pacote / Ruff | Conferir segunda passagem limpa. |
| C-QA-020 | Configuração de Ruff | A | qualidade do pacote / Ruff | Conferir ativação de regras em amostra. |
| C-QA-021 | Configuração e descoberta pytest | A | pytest / pre-commit / CI | Conferir testes coletados. |
| C-QA-022 | Hooks e pre-commit | A | pytest / pre-commit / CI | Registrar instalação e validação do hook, execução em caso limpo e bloqueios independentes por lint e por falha de teste. |
| C-QA-023 | Hooks locais do Ruff | A | pytest / pre-commit / CI | Verificar seleção de arquivos Python. |
| C-QA-024 | Hooks externos e revisão fixa | B | academic/git_ferramentas | Em ambiente acadêmico isolado executar hook com revisão fixada e conferir a revisão efetiva no registro. |
| C-QA-025 | Instalação e validação dos hooks | A | pytest / pre-commit / CI | Executar pre-commit install e pre-commit validate-config em clone de teste autorizado. Conferir hook instalado e retorno de validação. |
| C-QA-026 | Execução de hooks sobre o projeto | A | pytest / pre-commit / CI | Executar pre-commit run --all-files e conferir seleção de arquivos, resultados e códigos de saída. |
| C-QA-027 | Falha, correção e novo stage | A | pytest / pre-commit / CI | Introduzir violação de lint controlada, comprovar bloqueio, corrigir e repetir com sucesso. |
| C-QA-028 | Padrão AAA | A | pytest / pre-commit / CI | Executar o teste com Arrange, Act e Assert identificáveis e verificar que uma regressão simulada altera o resultado. |
| C-QA-029 | assert e AssertionError | A | pytest / pre-commit / CI | Observar falha ao inverter expectativa. |
| C-QA-030 | Testes unitários | A | pytest / pre-commit / CI | Conferir saída de uma única entrada. |
| C-QA-031 | Testes de integração | A | pytest / pre-commit / CI | Encadear leitura e transformação em teste de integração, conferindo schema e valores intermediários com amostra fixa. |
| C-QA-032 | Testes ponta a ponta | A | pytest / pre-commit / CI | Executar as três etapas em teste ponta a ponta com amostra fixa. Conferir origem, artefato final e saída esperada. |
| C-QA-033 | Testes de qualidade de dados | A | pytest / pre-commit / CI | Executar casos parametrizados para nulos, campos ausentes, duplicidades, tipos incorretos, booleanos e limites. Verificar também o caso válido. |
| C-QA-034 | Normalização e rejeição de nome vazio | B | academic/testes | Testar nome acentuado e só espaços. |
| C-QA-035 | Testes parametrizados | A | pytest / pre-commit / CI | Conferir um resultado por parâmetro. |
| C-QA-036 | Teste de exceção e mensagem | A | pytest / pre-commit / CI | Conferir classe e mensagem. |
| C-QA-037 | Execução da suíte e regressão deliberada | A | pytest / pre-commit / CI | Comparar execução original e alterada em exemplo. |
| C-QA-038 | pytest no pre-commit | A | pytest / pre-commit / CI | Introduzir regressão lógica que passa no lint e falha no pytest. Conferir código de saída do hook e bloqueio do commit. |
| C-QA-039 | Hooks locais e CI | A | pytest / pre-commit / CI | Executar CI sobre revisão sintética com hook local omitido e falha conhecida, verificando bloqueio remoto e correção. |
| C-QA-040 | Reprodução em ambiente limpo | A | pytest / pre-commit / CI | Comparar resultados em ambiente recém-preparado. |
| C-QA-041 | Exercício de qualidade por registro | B | academic/testes | Cobrir ausentes, None, booleanos, limites e negativos. |
| C-PRJ-001 | DVC | A | restauração DVC | Versionar duas revisões de dados de teste. Recuperar revisão anterior com DVC e comparar hash. Reproduzir estágio associado e conferir integridade dos resultados. |
