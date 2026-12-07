# F02.4 · Integração e viabilidade

**04/12/2026 · READY FOR REVIEW · 25 PASS, 0 FAIL, 0 NOT VERIFIED.** O proprietário aprovou a F02.3 e autorizou esta investigação. As duas junções conservaram as 1.227.029 observações elegíveis. A cobertura geográfica nacional é 99,7865% pelas regras textuais e 100% ao incluir um alias documentado. O IPCA cobre todos os meses. A aceitação formal e as escolhas para o ETL competem ao proprietário.

[Análise detalhada e tabelas por território](INTEGRATION_ANALYSIS.md) · [Métricas estruturadas](../../reports/discovery/integration_metrics.json) · [Fatores](../../reports/discovery/ipca_factors_exploratory.json) · [Inventário de qualidade](DATA_QUALITY_INVENTORY.md) · [Dicionário](DATA_DICTIONARY_DRAFT.md)

## Execução e verificações

Na raiz do FPIP, o executável absoluto de Python 3.13.2 identificado no ambiente executou `python -B -E scripts/discovery/assess_integration.py` com biblioteca padrão. A sessão isolada do PowerShell não localizou o binário no perfil. A consulta autorizada por caminho absoluto confirmou a versão e o ensaio terminou com código 0. O script lê o manifesto, valida todas as entradas, verifica CSV, faz as buscas, reavalia as chaves e revalida os originais antes de gravar os relatórios. A consulta documental pontual sobre o alias dispensou novo snapshot. [Ambiente](../ENVIRONMENT.md) · [Ensaio](../../scripts/discovery/assess_integration.py) · [Índices e fatores](../../scripts/discovery/integration_reference.py)

A conferência independente em Node reconstruiu as estratégias sobre a distribuição da F02.3 e o JSON original IBGE. Verificou 812 combinações (4 períodos contando o consolidado × 29 recortes × 7 estratégias), contagens por competência, sequência de identificadores e 18 fatores por produto inteiro em escala decimal. O ensaio experimental e o verificador concordaram. [Dados de perfilamento](../../reports/discovery/anp_profile.json) · [Manifesto](../../reports/discovery/acquisition_manifest.json)

## Produtos analíticos candidatos

Viabilidade se refere aos snapshots e aos campos disponíveis. Preço significa valor de venda observado. Qualquer média deve informar unidade física, período, universo e ponderação. As tabelas de produtos e indicadores definitivos aguardam aprovação.

| Produto e pergunta | Fontes e campos necessários | Grão e agregação candidatos | Viabilidade e limites |
|---|---|---|---|
| 1. Histórico integrado · Qual preço foi pesquisado, onde e quando? | ANP origem, CNPJ, data, produto, unidade, venda. IBGE código/UF/região e SGS mês. | Uma observação original enriquecida. Preservar chave e método do vínculo. | Viável em memória. Escopo de campos identificáveis, alias e vigência condicionam uso e divulgação. |
| 2. Indicadores mensais · Como variou cada combustível? | ANP data, produto, unidade e venda. | Mês × produto × unidade. Contagem, média e mediana. | Viável. Frequências e cobertura mudam por mês. Mostrar n. |
| 3. Municipais · Como se distribuem os preços na cidade pesquisada? | ANP venda/produto/unidade/data e IBGE código. | Município × mês × produto × unidade. Média, quantis e n. | Viável em 419 municípios observados no período. Suporte mensal pode ser baixo. |
| 4. Estaduais · Quais diferenças aparecem entre UFs? | ANP venda/produto/unidade/data e IBGE UF/código. | UF × mês × produto × unidade. Média agrupada e sensibilidade por município. | Viável em 27 UFs. Mix de municípios e quantidade de coletas variam. |
| 5. Regionais e nacionais · Qual o comportamento da amostra em cada escala? | ANP medidas e datas, IBGE região/UF/código. | Região ou Brasil × mês × produto × unidade. Médias e dispersão, n e municípios. | Viável nas cinco regiões. Sem volumes vendidos nem pesos populacionais. |
| 6. Ceará–Nordeste–Brasil · Quanto diferem os recortes no mesmo mês? | ANP preço/produto/unidade/mês e IBGE UF/região. | Três recortes, mesmo mês/produto/unidade. Diferenças e análise de pesos. | Viável. CE integra NE e ambos integram BR. Comparações são descritivas e dependentes. |
| 7. Bandeiras · Como diferem as observações por bandeira? | ANP bandeira, venda, produto, unidade, data e território. | Bandeira × mês × produto/unidade × território. N, mediana e média. | Viável para rótulos informados. Composição territorial, mix de postos e grupos pequenos dificultam inferência causal. |
| 8. Dispersão · Quão variados são os preços? | ANP venda, produto, unidade e data. IBGE para cortes territoriais. | Grupo homogêneo × período. Quartis, IQR, desvio e contagem. | Viável. Grupos pequenos e extremos exigem contexto. Critério de suporte em aberto. |
| 9. Valores reais · Como evoluiu o preço em poder de compra geral? | ANP venda, data, produto, unidade e SGS 433 por mês. | Observação com fator antes da agregação, depois série mensal comparável. | Viável com fatores validados. Base proposta e arredondamento pendentes. IPCA Brasil é geral. |
| 10. Etanol–gasolina · Qual a razão de preços em lugares e datas comparáveis? | ANP ETANOL e GASOLINA comum, BRL/L, venda, data e CNPJ. IBGE código. | Mesmo município/mês ou mesmo posto/dia. Razão das médias ou média das razões com denominador positivo. | Viável com 6.872 grupos município–mês e 268.098 posto–dia contendo ambos. Escolha altera o estimando. Não mede eficiência veicular. |
| 11. Cobertura · Onde e com qual frequência houve coletas? | ANP CNPJ, data, município, UF, produto. IBGE códigos e universo territorial. | Período × território/produto. N de observações, postos distintos, municípios e dias observados. | Viável para cobertura observada. O cadastro municipal fornece denominador territorial. Cobertura percentual de todos os postos exigiria cadastro próprio. |
| 12. Qualidade · Quanto é elegível e como cada vínculo foi obtido? | ANP, IBGE e SGS. Origem, chaves, status, unidades e taxas. | Fonte × semestre/competência × regra. Contagens, denominadores e reconciliações. | Viável. Falta estrutural, vazio completo, campo opcional, grafia e sinal estatístico pedem indicadores distintos. |

A contagem de 9.114 registros vazios explica a diferença entre volume estrutural e analítico. Valor de Compra está ausente em 100% do recorte e inviabiliza margem baseada em custo de aquisição. Complemento tem cerca de 77% de ausências. Foram 22.139 sinais IQR de preço de venda por produto/unidade/semestre. Sua interpretação exige contexto. Os números de observações por município alteraram a média mensal de gasolina comum em até R$ 0,1199/L no ensaio do Ceará. [Reconciliação por ID](DATA_QUALITY_INVENTORY.md) · [Sensibilidade e pareamento](INTEGRATION_ANALYSIS.md)

## Viabilidade técnica e reprodução

| Medição local | Resultado e interpretação |
|---|---|
| Dados em disco | Cinco snapshots somam 36.225.939 bytes. Os membros CSV somam 207.749.097 bytes (198,12 MiB) descomprimidos. A leitura direta dos ZIPs dispensou gravá-los fora dos arquivos. |
| Ensaio final F02.4 | 13,80 s do início da validação até a montagem dos resultados, antes da gravação. Leitura e ensaios dos três semestres em 4,63 s, 4,14 s e 4,72 s. Pico do conjunto de trabalho do processo Windows de 275.349.504 bytes (262,59 MiB). Medição de uma execução local, sem tracemalloc. |
| Evidência F02.3 | Perfilamento mais amplo em 267,86 s, com tracemalloc ligado. Pico rastreado de 545,41 MiB e pico residente de 1,27 GiB. Os quatro perfis somam 7.404.463 bytes. Cargas de trabalho diferentes. |
| Saídas F02.4 | Métricas 596.536 bytes e fatores 6.597 bytes, total 603.133 bytes. Sem tabela de observações materializada. |
| Capacidade demonstrada | Leitura integral de 1.236.143 registros em fluxo, estado de unicidade limitado por semestre, índice municipal de 5.571 registros e tabela de 18 taxas. Lotes sucessivos são viáveis conservando contadores e o índice das chaves entre lotes. A partição por semestre só permite descarte do índice após comprovar períodos disjuntos. Quantis e unicidade globais exigem estado ou passagem adicional. |

CSV e JSON foram lidos nesta fase e os relatórios agregados foram gravados em JSON. CSV é candidato a intercâmbio com contrato de delimitador, encoding e precisão. JSON serve a manifestos e métricas. Parquet é candidato a fatos colunares com tipos explícitos para data, identificadores e decimais. Pandas com `chunksize` pode reduzir o volume carregado a cada lote. Dtypes textuais explícitos protegeriam zeros iniciais. Backend Parquet, compatibilidade com Python 3.13.2, tempo, memória, tamanho final e leitura de ida e volta com tipos preservados permanecem NOT VERIFIED na máquina. [Leitura em lotes no Pandas](https://pandas.pydata.org/docs/reference/api/pandas.read_csv.html) · [Escrita Parquet](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_parquet.html)

DVC admite remoto em diretório local e permite rastrear cópias por metadados mantendo os binários fora do Git. Um cenário estimado de três cópias físicas dos cinco snapshots (originais, cache e remoto) requer 108.677.817 bytes, antes de metadados e versões adicionais. Links e deduplicação podem alterar o espaço real. Um remoto no mesmo disco não protege contra perda desse disco nem dá acesso a terceiros. Instalação, configuração, consumo efetivo e restauração ficam NOT VERIFIED. A compatibilidade com custo financeiro zero pressupõe o espaço local já disponível. [Armazenamento local do DVC](https://s.dvc.org/user-guide/data-management/remote-storage) · [Ambiente medido](../ENVIRONMENT.md)

Para reprodução, a proposta é versionar scripts, metadados, URLs oficiais, hashes e instruções de obtenção. O usuário obtém os insumos oficiais em seu ambiente ou usa uma cópia autorizada correspondente ao manifesto. Se o serviço entregar uma revisão diferente, registrar nova versão e novos resultados. A reprodução byte a byte depende de acesso lícito às versões correspondentes. Na ANP a via manual está autorizada por DEC019 e a HTTP automatizada segue NOT VERIFIED. Licença específica e redistribuição de dados e derivados seguem em aberto. [Catálogo](SOURCE_CATALOG.md) · [Aquisição](F02_2_DATA_ACQUISITION_REPORT.md)

## Aceitação técnica

| ID | Critério | Estado | Evidência |
|---|---|---|---|
| AC01 | Integridade dos cinco snapshots | PASS | Cinco SHA-256 e tamanhos conferidos antes da análise e ao final. |
| AC02 | Granularidade | PASS | Observação por revenda, produto, dia e unidade. Um registro por município IBGE e por mês SGS. |
| AC03 | Hierarquia IBGE | PASS | 5.571 localidades resolvidas pelos dois ramos avaliados. |
| AC04 | Boa Esperança do Norte | PASS | 5101837 resolvido pelo ramo imediato em MT/CO. |
| AC05 | Correspondência exata | PASS | 0/1.227.029 linhas e 0/419 chaves, rótulos literais. |
| AC06 | Etapas de normalização | PASS | Sete etapas medidas por recorte, incluindo etapa documental. |
| AC07 | Colisões de referência | PASS | Zero em cada índice nacional nome + UF. |
| AC08 | Taxas | PASS | Dois denominadores explícitos, Brasil, NE, CE, 27 UFs e três semestres. |
| AC09 | Exceções e ambiguidades | PASS | Inventário de 419 chaves, um alias em RS, zero ambíguas. |
| AC10 | Cardinalidade geográfica | PASS | Uma saída por entrada elegível, código único e sequência de ordinais conferida. |
| AC11 | Integração mensal | PASS | Competência derivada da data da coleta, taxa encontrada em todas as elegíveis. |
| AC12 | Cobertura e cardinalidade do SGS | PASS | 18/18 meses, zero duplicatas ou perdas. |
| AC13 | Método monetário | PASS | Produto composto sobre (t,T] com taxas em percentual. |
| AC14 | Fatores validados | PASS | 18 equivalências exatas por produto de frações e exemplos controlados. |
| AC15 | Deflação e base | PASS | Agosto/2025 com taxa negativa e fator 1 em junho/2026. |
| AC16 | Unidades | PASS | 26.677 registros GNV, dois rótulos em m³. Litros segregados. |
| AC17 | Chave normalizada | PASS | 1.227.029 distintas, zero colisões ou conflitos entre elegíveis. |
| AC18 | Qualidade | PASS | 27 IDs históricos reconciliados com efeito, teste e decisão. |
| AC19 | Produtos | PASS | 12 perguntas, grãos e condições avaliados abaixo. |
| AC20 | Limites estatísticos | PASS | 54 comparações de peso e duas granularidades de pareamento. |
| AC21 | Viabilidade computacional | PASS | Leitura integral, tempo, memória, bytes e estratégia de lotes avaliados. |
| AC22 | DVC local | PASS | Viabilidade documental, espaço e limite de restauração avaliados. |
| AC23 | Saídas estruturadas | PASS | Dois JSONs lidos e confrontados com as distribuições da F02.3. |
| AC24 | Originais preservados | PASS | Integridade final igual à inicial. Nenhum registro individual corrigido persistido. |
| AC25 | Escopo exploratório | PASS | Scripts sob discovery e relatórios agregados. ETL definitivo reservado a fase posterior. |

A F02.4 está tecnicamente concluída. O resultado permite consolidar a descoberta na F02.5 pela autorização condicional do proprietário. O parecer registra viabilidade no recorte medido e submete as regras candidatas à revisão.
