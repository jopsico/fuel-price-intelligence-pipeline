# Testes, DVC e controles de engenharia

Os nomes abaixo identificam suítes ou inspeções planejadas. A entrada normal deve ser exercitada em subprocesso nos testes ponta a ponta. Fixtures públicas mínimas são geradas deterministicamente com valores fictícios. Testes padrão bloqueiam a rede e usam diretórios temporários. Um marcador explícito habilita regressão real, restauração, benchmark ou serviço remoto. Para os TA transversais, o oráculo é aplicado sob o mesmo manifesto de referência da F03. [Critérios e oráculos completos](../requirements/ACCEPTANCE_CRITERIA.md)

| ID | Suíte ou inspeção prevista | Condição observável |
| --- | --- | --- |
| TA-001 | integration/transport | Simular GET 200 nas APIs e indisponibilidade ANP. Com ZIP autorizado registrar a alternativa e ler três fontes. Sem original válido, falhar na aquisição. |
| TA-002 | integrity/manifest | Alterar um byte em cópia sintética do mesmo tamanho. A etapa dependente deve parar antes de emitir fatos. Manifesto íntegro segue. |
| TA-003 | integration/readers | CSV com cabeçalho incompatível, ZIP truncado e raiz JSON escalar geram falha estrutural ou de integridade conforme causa. Um registro de largura incorreta delimitável recebe rejeição individual. |
| TA-004 | e2e/volume | Extrair amostras controladas de 9.999 e 10.000 registros totais. Mostrar falha e sucesso do limiar. Na execução real apresentar por fonte e componente ANP com conteúdo. |
| TA-005 | integrity/lineage | Reordenar lotes da mesma versão conservando ordinais. Cada origem recupera a linha inicial. Alterar snapshot cria outra identidade. Chave repetida gera diagnóstico. |
| TA-006 | quality/eligibility | Comparar linha só de espaços, preço sem CEP, CNPJ inválido e cidade sem UF. Validar a tabela de elegibilidade e a contagem exclusiva dos vazios. |
| TA-007 | quality/purchase | Verificar presença na origem, contagem de vazios e ausência do campo analítico e de margem nos cinco produtos. |
| TA-008 | quality/duplicates | Injetar as cinco classes de RB-004. Inverter a ordem de processamento. Representante e contagens devem coincidir, e nenhum preço conflitante compõe estimando único. |
| TA-009 | unit/identifiers | Testar identificador sintético com zero inicial, caracteres alheios, DV incorreto e CEP vazio. Conferir normalizado, diagnóstico e elegibilidade independente do endereço. |
| TA-010 | integration/ibge | Exercitar ambos concordantes, apenas alternativo, ambos conflitantes e dois códigos com mesma chave normalizada. Nenhum conflito admite atribuição silenciosa. |
| TA-011 | integration/geo | Testar alias no RS, grafia idêntica em outra UF, chave incompleta, chave ambígua e nome desconhecido. Conferir ordinais e total de saídas. |
| TA-012 | unit/domains | Testar os seis produtos, as duas grafias de m³, um rótulo novo e GNV por litro. Aceitar apenas combinações documentadas. |
| TA-013 | unit/quartiles | Com [1,2,3,4,20], Q1=2, Q3=4 e limite superior=7. Sinalizar apenas 20 e mantê-lo. Separar zero, negativo, inválido e ausente. |
| TA-014 | integration/calendar | Testar 31/01 e 01/02, data impossível, mês ausente e mês duplicado. Datas corretas usam o próprio mês. Chaves inválidas ou ambíguas recebem estado. |
| TA-015 | regression/ipca | Comparar as 18 competências com produto independente e referência integral sob o contrato decimal. Na base fator 1. Para julho–setembro/2025 usar (1−0,0011)×(1+0,0048). |
| TA-016 | integration/decimal_io | Verificar empates +1,2345 e −1,2345 a três casas (+1,235 e −1,235), taxa negativa, fator de 15 casas, real de oito e igualdade dos agregados após exportar/importar. |
| TA-017 | unit/territorial | Município A com vendas [2,4], B com [10]. Média por observação=16/3, média municipal=6,5. Conferir contagens, mediana=4 e composição dos níveis. |
| TA-018 | quality/brands | Usar duas grafias de marca e uma ausência. Manter dois grupos nomeados, diagnosticar a ausência e reconciliar com universo elegível. |
| TA-019 | integration/pairs | Dois pares (etanol, gasolina) (2,4) e (6,8) produzem 0,625 na média das razões e 8/12 na razão das médias. Inserir órfã, aditivada e denominador zero e conferir elegibilidade. |
| TA-020 | quality/reconcile | Uma origem com três falhas conta uma vez na rejeição e três nos motivos. Testar n=9/10 e postos=2/3 para observações e pares, mantendo grupos sinalizados. |
| TA-021 | e2e/products | A partir de três entradas sintéticas conferir os cinco contratos reabertos, origens e totais. Falha na quinta saída impede marcar o lote como completo. |
| TA-022 | unit/config | Executar com diretórios distintos e parâmetro inválido. O segundo caso registra campo inválido antes de iniciar extração. |
| TA-023 | e2e/entry | Iniciar por um comando em ambiente limpo e seguir IDs entre entradas, etapas e cinco saídas. Falha na extração impede consumo de resultados anteriores. |
| TA-024 | e2e/interruption | Interromper antes de completar a carga. A versão completa anterior continua utilizável. Reexecutar com as mesmas entradas produz um único conjunto íntegro. |
| TA-025 | integration/logging | Executar uma operação com e sem o decorador funcional, conferir retorno, evento e propagação. Induzir erro recuperável e fatal. Os logs distinguem ambos, permitem ligar o evento à execução e omitem valores sensíveis. |
| TA-026 | reproduction/dvc | Versionar duas revisões sintéticas, restaurar a primeira em pasta separada e comparar SHA-256. Repetir com snapshots autorizados e registrar acesso necessário. |
| TA-027 | academic/evidence | Verificar relatório por ID, executar casos A/B e conferir materiais C contra células. Amostrar também todos os decoradores e os limites descritos no plano. |
| TA-028 | review/privacy | Incluir sentinela de segredo, caminho pessoal e arquivo de origem. Bloquear publicação até exclusão e revisão autorizada. |
| TA-029 | review/submission | Reproduzir as instruções dos dois idiomas, verificar acesso ao link e obter comprovante datado do portal na fase autorizada. |
| TA-030 | quality/context | Subdividir um conjunto sinalizado e reconciliar contagens com o total do semestre. |
| TA-031 | review/chart | Se priorizado, comparar pontos e rótulos contra DP-02 no mesmo mês e território. |
| TA-032 | review/scope | Inspecionar dependências e executar a entrega obrigatória sem esses componentes. |
| TA-033 | reproduction/clean | Restaurar em pasta limpa e comparar dados lógicos ordenados, tipos e manifesto. Isolar horários e IDs de execução do comparador. |
| TA-034 | regression/determinism | Executar duas ordens e dois tamanhos de lote com duplicatas e empates. Comparar chaves e valores decimais na escala contratada. |
| TA-035 | integrity/provenance | Retirar manifesto ou adulterar entrada. A versão afetada não pode ser consumida como completa. |
| TA-036 | integration/interfaces | Substituir leitor por fixture, exercitar transformação e verificar que seu teste não exige rede nem escrita. |
| TA-037 | integration/strategies | Executar dois comportamentos compatíveis no mesmo consumidor com casos de sucesso e falha. Registrar justificativa e limites. |
| TA-038 | tools/ruff | Ruff lint e verificação de formato terminam sem ocorrências. Introduzir violação em cópia controlada e observar bloqueio. |
| TA-039 | tools/coverage | Relatório identifica escopo e exclusões justificadas. Para 89/100 linhas falhar meta. Para 90/100 exigir também os cenários comportamentais. |
| TA-040 | integration/events | Conferir início e desfecho por tarefa e detectar tarefa iniciada numa execução interrompida. |
| TA-041 | integration/paths | Configurar raízes distintas contendo espaços e comparar resultados lógicos. |
| TA-042 | review/privacy | Inventário revisado e fixtures sintéticas aptas a CI. Arquivo real sem autorização bloqueia envio. |
| TA-043 | unit/config | Usar sentinela fictícia em variável local e entrada inválida. Verificar diagnóstico sem conteúdo secreto ou avaliação dinâmica. |
| TA-044 | integration/windows_ci | Usar a entrada documentada nos dois ambientes e comparar saídas sintéticas e status. Registrar versões, inclusive Python. |
| TA-045 | performance/time | Cronometrar por relógio monotônico da abertura dos insumos locais até confirmação dos cinco produtos persistidos. Registrar máquina, carga concorrente e duração. |
| TA-046 | performance/rss | Medir pico de working set/RSS, incluir processos filhos simultâneos se existirem. Registrar instrumento, granularidade e limitações. Apenas tracemalloc é insuficiente. |
| TA-047 | review/cost | Inventariar serviços, licenças e armazenamento da execução. Nenhum recurso pago como pré-requisito. |
| TA-048 | reproduction/readme | Seguir cada idioma em ambiente limpo e conferir cinco saídas, limitações e recuperação. |
| TA-049 | packaging/install | Construir distribuição em isolamento, instalar em ambiente limpo e executá-la a partir de outro diretório. |
| TA-050 | e2e/concurrent | Interromper carga e simular reexecução concorrente. Examinar a versão visível durante e após recuperação. |
| TA-051 | tools/hooks_ci | Observar hook e execução CI falhando com regressão sintética, corrigir, repetir e registrar as duas evidências por revisão. |
| TA-052 | integrity/real_manifest | Antes de aplicar oráculos da F02, comparar cinco SHA-256 e bytes ao manifesto. Identificar três ANP, um IBGE e um BCB e sua revisão. Divergência invalida a comparação histórica. |
| TA-053 | regression/real_counts | CSV sem cabeçalho com 429.523, 384.208 e 422.412 linhas. No primeiro semestre 9.114 vazias, nos demais zero. Reconciliar 1.236.143 = 1.227.029 + 9.114. Verificar schema de 16 colunas. |
| TA-054 | regression/real_geo | 5.571 códigos únicos, cinco regiões, 27 UFs, 5.570 ramos duplos concordantes e um alternativo. Reconstruir 419 chaves, 418 antes do alias e 419 depois. Ganho 2.620 linhas (817/973/830). Com alias, 1.227.029 vínculos únicos e zero ausências/ambiguidades nas elegíveis. Ceará 35.154/11, Nordeste 238.103/91. |
| TA-055 | regression/real_ipca | 18 competências únicas. Esperar 1.227.029 datas elegíveis vinculadas. Conferir cada fator recalculado com JSON exploratório à mesma escala. Janeiro/2025 1,076001909 a nove casas, maio/2026 1,0016 e junho/2026 1. Verificar nominal fictício 100 na base e a deflação de agosto. |
| TA-056 | regression/real_keys | Seis categorias, 26.677 GNV por m³, 1.200.352 por litro. Conferir 1.227.029 chaves únicas, zero conflito entre elegíveis e 9.114 incompletas. Recalcular após normalização e entre semestres. |
| TA-057 | regression/real_quality | Validar as contagens por semestre do inventário DQ abaixo. Venda com 7.140, 7.404 e 7.595 sinais IQR, somando 22.139. Compra ausente nas 1.236.143 entradas. Complemento e bairro podem estar ausentes em fatos elegíveis. |
| TA-058 | regression/real_pairs | Comparar 268.098 pares completos posto–dia, 55.248 só gasolina, 3.546 só etanol. Em município–mês, 6.872 com ambos, 60 só gasolina. Documento de reconciliação obrigatório para qualquer mudança de elegibilidade. |
| TA-059 | regression/real_weights | Para gasolina comum BRL/L, CE em fev/2025 tem média por observação aproximadamente 6,4075 e média das médias municipais 6,5275. Comparar a mesma medida e universo com o JSON F02.4 à precisão publicada e explicar diferenças. |
| TA-060 | integration/lineage | Para uma observação de fixture seguir origem através de DP-01 até o grupo de DP-02, depois reconstruir seu conjunto de contribuintes. Conferir que mudar um preço de entrada altera o agregado previsto. |
| TA-061 | quality/support | Em preço e em pares testar (n,postos)=(9,3),(10,2),(10,3),(0,0). Flags esperadas verdadeiro, verdadeiro, falso, verdadeiro. Denominador zero retorna nulo e contagem zero. Não suprimir grupo observado com flag. |
| TA-062 | quality/conflicts | Mesmo CNPJ/produto/dia/unidade e mesmo preço com duas bandeiras divergentes: preservar as duas origens, uma contribuição no grão independente e bloquear atribuição de bandeira. Repetir com preços diferentes e verificar isolamento de medida. |
| TA-063 | e2e/recovery | Injetar falha em cada etapa em execução previamente bem-sucedida. Visibilidade externa continua apontando ao último conjunto completo. Após recuperação, cinco produtos reaparecem juntos, com versões e contagens da nova tentativa. |

## Diagnósticos, componentes e regressão

| ID | Campo | Componente | Teste de referência | Resultado a verificar |
| --- | --- | --- | --- | --- |
| DQ-ANP-20251-01 | Valor de Compra | eligibility / reconcile | TA-057 | Preservar compra na origem e auditar ausência. |
| DQ-ANP-20251-02 | Registro completo | eligibility / reconcile | TA-053 | Conferir grupo literal de vazios, contar sem conteúdo uma vez. |
| DQ-ANP-20251-05 | Valor de Venda | normalize / indicators | TA-057 | Reproduzir limites por grupo e manter sinais válidos. |
| DQ-ANP-20251-23 | Todas as 16 colunas | eligibility / reconcile | TA-053 | Classificar o bloco final antes de deduplicar. |
| DQ-ANP-20251-10 | Complemento | eligibility / reconcile | TA-057 | Contar inclusive espaços em complemento, sem perda de observação elegível. |
| DQ-ANP-20251-11 | Bairro | eligibility / reconcile | TA-057 | Medir falta de bairro por semestre e manter elegibilidade independente. |
| DQ-ANP-20251-12 | Valor de Venda | normalize / indicators | TA-053 | Identificar ausência de venda e bloqueio específico de preço. |
| DQ-ANP-20251-13 | Data da Coleta | eligibility / reconcile | TA-055 | Medir data ausente no bloco vazio e conferir vínculo nas válidas. |
| DQ-ANP-20251-14 | Produto | eligibility / reconcile | TA-056 | Diagnosticar falta de produto e impedir grupo indefinido. |
| DQ-ANP-20251-15 | Unidade de Medida | eligibility / reconcile | TA-056 | Diagnosticar unidade ausente e restringir agregação. |
| DQ-ANP-20251-16 | CNPJ da Revenda | normalize / eligibility | TA-056 | Manter origem com CNPJ ausente e testar inelegibilidade de chave. |
| DQ-ANP-20251-17 | Estado - Sigla | eligibility / reconcile | TA-054 | UF ausente gera chave incompleta, preservar origem. |
| DQ-ANP-20251-18 | Municipio | eligibility / reconcile | TA-054 | Município ausente gera chave incompleta. |
| DQ-ANP-20252-01 | Valor de Compra | eligibility / reconcile | TA-057 | Preservar compra na origem e auditar ausência. |
| DQ-ANP-20252-05 | Valor de Venda | normalize / indicators | TA-057 | Reproduzir limites por grupo e manter sinais válidos. |
| DQ-ANP-20252-24 | Unidade de Medida | eligibility / reconcile | TA-056 | Mapear 8.732 grafias m3 para BRL/m³, manter rótulo de origem. |
| DQ-ANP-20252-25 | CNPJ da Revenda | normalize / eligibility | TA-056 | Preservar zeros em CNPJ de 14 dígitos sem pontuação. |
| DQ-ANP-20252-10 | Complemento | eligibility / reconcile | TA-057 | Contar inclusive espaços em complemento, sem perda de observação elegível. |
| DQ-ANP-20252-11 | Bairro | eligibility / reconcile | TA-057 | Medir falta de bairro por semestre e manter elegibilidade independente. |
| DQ-ANP-20261-01 | Valor de Compra | eligibility / reconcile | TA-057 | Preservar compra na origem e auditar ausência. |
| DQ-ANP-20261-05 | Valor de Venda | normalize / indicators | TA-057 | Reproduzir limites por grupo e manter sinais válidos. |
| DQ-ANP-20261-10 | Complemento | eligibility / reconcile | TA-057 | Contar inclusive espaços em complemento, sem perda de observação elegível. |
| DQ-ANP-20261-11 | Bairro | eligibility / reconcile | TA-057 | Medir falta de bairro por semestre e manter elegibilidade independente. |
| DQ-IBGE-001 | microrregiao | geography | TA-054 | Confirmar 5101837 pelo ramo alternativo. |
| DQ-IBGE-002 | nome | geography | TA-054 | Conferir 232 grupos nacionais e unicidade por UF antes da busca. |
| DQ-IBGE-003 | id e níveis geográficos | geography | TA-054 | Validar data da versão e limitação histórica. Vigência não comprovada. |
| DQ-BCB-001 | valor | inflation | TA-055 | Validar 18 taxas mensais, inclusive deflação, por produto composto independente. |

As fixtures incluem linha só com espaços, ausência opcional, data e preço inválidos, preços zero/negativo, CNPJ e CEP com zero inicial, DV inválido, cópia exata entre lotes, conflito de preço e de bandeira. Para geografia incluir homônimos em UFs diferentes, colisão dentro da mesma UF, nome desconhecido, alias correto e fora do RS, ramos alternativo e divergentes. Exercitar unidade desconhecida, GNV nas duas grafias, mês ausente/duplicado, taxa negativa, base e empate de arredondamento. Para agregação, testar par incompleto, denominador zero, limites de suporte e pesos distintos. Na carga injetar falha na quinta família, interrupção antes/depois da troca do ponteiro, dois escritores e leitores usando o manifesto anterior.

Em reprodução real, comparar contagens do parser e da chave, desvios por validação, vínculo do alias, ramos do IBGE, 18 fatores, pareamentos e sensibilidade de pesos com os relatórios históricos. Os valores esperados pertencem ao teste local. As funções de produção calculam a partir da entrada. Cobertura pytest-cov ≥90% das linhas de produção, com relatório por módulo incluindo módulos ainda não importados e sem exclusões para atingir a meta.

## DVC local e revisões

1. Na fase autorizada, rastrear os cinco snapshots com arquivos .dvc e manifesto SHA-256. Configurar por máquina remoto em diretório local fora do repositório, cache e saídas. Deixar endereço pessoal em configuração local ignorada. Git versiona ponteiros, dvc.yaml, dvc.lock, manifesto seguro, código e locks de dependências.
2. Propor **um estágio DVC de reprodução offline** cuja ação é a entrada Python completa. Dependências: originais rastreados, manifesto, pacote, regras, versão do alias e arquivos de configuração/ambiente fixados. Saída DVC: conjunto local privado de reprodução em raiz dedicada, contendo os cinco produtos e manifesto. Cada execução do estágio trabalha nessa raiz isolada da versão corrente do usuário. Eventos voláteis da sessão ficam fora da comparação lógica. Aquisição explícita ocorre fora do grafo e gera outra versão de dados. [Semântica de dvc repro](https://doc.dvc.org/command-reference/repro)
3. Após execução e verificação, dvc push envia dados somente ao remoto local autorizado. Registrar revisão Git, versão DVC, hashes SHA-256 de cada entrada e identificadores das saídas. Em outro diretório, obter a revisão do código, configurar o mesmo remoto e usar dvc pull. Conferir os cinco arquivos contra o manifesto antes da reprodução. A cópia restaurada deve ter os mesmos bytes da entrada original.
4. Rodar dvc repro com dependências locais. Para demonstrar execução real mesmo com cache, usar reprodução forçada sem run-cache e guardar o log das tarefas Python. Comparar os conteúdos canônicos ordenados com a execução original, separando UUIDs e tempos. Em cópia sintética controlada alterar um byte e demonstrar falha de integridade. Restaurar a revisão anterior e registrar hashes e resultado. Terceiros precisam de acesso autorizado aos bytes ou ao remoto.

## Pacote, hooks e CI

pyproject.toml declara metadados, console script, backend Setuptools, grupos, configuração Ruff/pytest/coverage. O build isolado por python -m build deve produzir wheel e sdist. Testar instalação editável em desenvolvimento e a wheel em ambiente limpo fora da raiz, incluindo import, versão e CLI. Construir a partir da sdist em ensaio separado. Em Windows verificar caminhos com espaço, encoding, locks, substituição de ponteiro, hooks e DVC local.

Pre-commit fixa revisão dos hooks e usa o mesmo Ruff para lint e format --check. Incluir hook pytest rápido. Em clone de teste, inserir import inutilizado e observar bloqueio de commit; corrigir e injetar regressão lógica que passa no lint, demonstrando novo bloqueio por pytest. Guardar códigos de saída e commit bem-sucedido após correção. Na CI GitHub Actions, provisionar Python e dependências fixadas, instalar o pacote, verificar formato/lint, rodar suíte sintética e cobertura, construir distribuições e exercitar a CLI instalada. Comparar smoke test Windows/Linux. Usar permissões mínimas de leitura, sem segredos, remoto DVC ou material do professor. Guardar ID e logs do workflow quando a execução remota for autorizada. Aprovação operacional de restauração, hooks e CI requer execução posterior.
