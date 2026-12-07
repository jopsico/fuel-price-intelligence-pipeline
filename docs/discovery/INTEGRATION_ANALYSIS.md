# F02.4 · Análise das integrações experimentais

Em 04/12/2026, foram relacionados em memória os três CSVs semestrais da ANP, o cadastro de Localidades do IBGE e a série 433 do SGS/BCB. O identificador técnico de origem combina o snapshot verificado (SHA-256) e a posição do registro CSV lógico, contando o cabeçalho como posição 1. Todos os relatórios expõem apenas contagens, agregados e chaves municipais públicas. [Métricas completas](../../reports/discovery/integration_metrics.json) · [Fatores completos](../../reports/discovery/ipca_factors_exploratory.json)

## Contratos e elegibilidade

| Fonte | Unidade observada e tipos | Chave e cardinalidade observadas | Limite |
|---|---|---|---|
| ANP | Um preço de revenda pesquisado em estabelecimento, produto, data e unidade. 16 campos de texto. Venda decimal com vírgula ou inteiro textual. | Várias observações por município/UF e por mês. Chave candidata de quatro campos única no recorte. | Amostragem semanal e frequências desiguais. Município vem escrito, sem código IBGE. |
| IBGE | Um objeto por município. Código inteiro de sete dígitos, nome textual e dois ramos com UF e região. | 5.571 códigos únicos, 27 UFs, cinco regiões. 232 grupos de homônimos abrangem 505 municípios. | Cadastro observado em 04/12/2026, posterior às coletas. |
| BCB | Um objeto por competência nacional. Data textual no primeiro dia do mês e variação percentual mensal em texto com ponto. | 18 competências distintas, de 2025-01 a 2026-06. | Uma taxa nacional para todas as observações do mês. |

O parser contou 1.236.143 registros, dos quais 9.114 com todos os campos vazios. Nas 1.227.029 linhas com conteúdo havia município, UF, data válida e os quatro campos da chave candidata. No CSV completo, 9.114 registros careciam de município ou UF e de data. Esses registros ficam contabilizados no Brasil e em 2025.1, sem atribuição a UF, região ou mês. Nos recortes territoriais, o denominador abrange apenas linhas localizáveis nesse território.

### Hierarquia do IBGE

A raiz de cada objeto fornece `id` e `nome`. O ramo principal é `microrregiao.mesorregiao.UF` e o alternativo é `regiao-imediata.regiao-intermediaria.UF`. Em ambos, `id`, `sigla` e `nome` descrevem a UF, e `regiao.id`, `regiao.sigla` e `regiao.nome` descrevem a região. A comparação dos objetos UF completos encontrou 5.570 concordâncias e zero divergências. Em Boa Esperança do Norte, código 5101837, a microrregião é nula. O ramo alternativo fornece 51/MT/Mato Grosso e 5/CO/Centro-Oeste. A resolução alcançou 5.571/5.571 registros. Na ANP, zero divergências entre a região informada e a região do estado associado.

### Estratégias cumulativas no Brasil

Cada etapa construiu um índice para os 5.571 municípios, considerando UF e nome juntos. Houve zero colisões entre códigos distintos em todas as etapas. A normalização usa NFC, depois caixa Unicode, redução de espaços, decomposição e remoção das marcas de acento. A etapa de separadores converte hífens e apóstrofos especificados em espaço. O alias se aplica apenas ao par literal documentado. A busca manteve o valor original e a lista de candidatos em cada etapa. Nenhuma associação utilizou similaridade aproximada.

| Última estratégia aplicada | Correspondência única | Sem correspondência | Ambíguas | % das linhas elegíveis | Chaves únicas correspondidas / 419 | % das chaves |
|---|---:|---:|---:|---:|---:|---:|
| Exata | 0 | 1.227.029 | 0 | 0,0000% | 0/419 | 0,0000% |
| Unicode NFC | 0 | 1.227.029 | 0 | 0,0000% | 0/419 | 0,0000% |
| Capitalização | 716.816 | 510.213 | 0 | 58,4188% | 252/419 | 60,1432% |
| Espaços | 716.816 | 510.213 | 0 | 58,4188% | 252/419 | 60,1432% |
| Acentos | 1.224.409 | 2.620 | 0 | 99,7865% | 418/419 | 99,7613% |
| Separadores | 1.224.409 | 2.620 | 0 | 99,7865% | 418/419 | 99,7613% |
| Alias documental | 1.227.029 | 0 | 0 | 100,0000% | 419/419 | 100,0000% |

As taxas são únicas/elegíveis e chaves originais distintas com um código/chaves originais distintas elegíveis. A ANP usa caixa alta e o cadastro usa nomes próprios. A remoção de acentos recuperou outras 166 chaves que a normalização de caixa e espaços deixou em aberto. O inventário `municipal_keys` conserva para cada uma das 419 chaves o rótulo original, UF, observações por semestre, candidatos por estratégia e nome resolvido. Uma chave pode ocorrer em vários semestres.

**Divergência após os separadores.** SANTANA DO LIVRAMENTO/RS ficou sem candidato nas seis primeiras estratégias. Houve 817 observações em 2025.1, 973 em 2025.2 e 830 em 2026.1. A Receita Federal relaciona a grafia sem apóstrofo e Sant'Ana do Livramento/RS ao código 4317103. O IBGE confirma esse código e documenta variações históricas do nome. A explicação sustentada é uma diferença ortográfica entre cadastros. A equivalência histórica de limites municipais em cada mês permanece NOT VERIFIED. O uso desse alias no ETL aguarda decisão. Sem ele, as 2.620 linhas permanecem explicitamente sem correspondência. [Tabela da Receita Federal](https://www.gov.br/receitafederal/dados/municipios.csv/view) · [Ficha municipal do IBGE](https://www.ibge.gov.br/cidades-e-estados/rs/santana-do-livramento.html) · [Histórico municipal do IBGE](https://www.ibge.gov.br/biblioteca/visualizacao/dtb/riograndedosul/santanadolivramento.pdf)

### Reconciliação territorial final com o alias candidato

| Período | CSV Brasil | Vazias | Brasil · elegíveis / chaves | Nordeste · elegíveis / chaves | Ceará · elegíveis / chaves |
|---|---:|---:|---:|---:|---:|
| 2025.1 | 429.523 | 9.114 | 420.409 / 409 | 83.107 / 89 | 10.919 / 11 |
| 2025.2 | 384.208 | 0 | 384.208 / 414 | 69.261 / 91 | 11.211 / 11 |
| 2026.1 | 422.412 | 0 | 422.412 / 417 | 85.735 / 89 | 13.024 / 11 |
| Período inteiro | 1.236.143 | 9.114 | 1.227.029 / 419 | 238.103 / 91 | 35.154 / 11 |

Em cada célula territorial, linhas elegíveis = não vazias = correspondidas, e chaves distintas = correspondidas. Ambas as taxas finais são 100%, com zero não correspondidas e zero ambíguas. Os totais de chaves do período contam a união. Ceará e Nordeste já chegam a 100% com acentos. No Ceará, apenas caixa e espaços resolvem 29.980 linhas e sete chaves. No Nordeste, resolvem 173.292 linhas e 63 chaves. As 11 chaves do Ceará correspondem a 11 dos 184 municípios no snapshot.

| UF | Observações elegíveis e correspondidas | Chaves distintas e correspondidas |
|---|---:|---:|
| AC | 4.260 | 2 |
| AL | 13.253 | 5 |
| AM | 15.137 | 3 |
| AP | 2.410 | 2 |
| BA | 62.911 | 28 |
| CE | 35.154 | 11 |
| DF | 12.009 | 1 |
| ES | 24.140 | 10 |
| GO | 47.643 | 16 |
| MA | 25.787 | 11 |
| MG | 119.806 | 54 |
| MS | 13.512 | 5 |
| MT | 22.278 | 7 |
| PA | 26.548 | 12 |
| PB | 18.031 | 6 |
| PE | 45.631 | 18 |
| PI | 14.475 | 4 |
| PR | 81.535 | 26 |
| RJ | 102.826 | 27 |
| RN | 14.373 | 4 |
| RO | 15.328 | 6 |
| RR | 4.726 | 1 |
| RS | 92.534 | 35 |
| SC | 45.156 | 16 |
| SE | 8.488 | 4 |
| SP | 347.351 | 100 |
| TO | 11.727 | 5 |

Somando as 27 UFs, obtêm-se 1.227.029 linhas e 419 municípios distintos. A cobertura do cadastro nacional foi 419/5.571 (7,52%). A matriz completa semestre × UF × estratégia está em `geography`, inclusive contagens de registros vazios, incompletos, únicos, ausentes e ambíguos, chaves distintas e as duas taxas. Semestre e Brasil incluem vazios de UF desconhecida apenas no total estrutural. [Métricas territoriais](../../reports/discovery/integration_metrics.json)

## Cardinalidade e normalizações da ANP

As duas associações seguem N:1. O ensaio realizou buscas à esquerda com uma saída por registro não vazio e manteve o ordinal original. Nos estágios intermediários, o inventário registrou a ausência de vínculo para cada chave afetada. Para cada semestre, a contagem de saídas final e o SHA-256 da sequência ordenada de ordinais coincidiram com a entrada, tanto na geografia como na competência. A multiplicidade foi verificada nos índices de referência e no fluxo das observações. As 419 chaves chegaram a 419 códigos distintos. A implementação futura precisa conservar resultados sem vínculo e ambiguidades explicitamente.

| Campo | Representação experimental e efeito |
|---|---|
| CNPJ e CEP | Remoção de pontuação e espaços do CNPJ, mantendo 14 dígitos em texto. A representação mudou em 842.821 linhas. O CEP mantém oito dígitos, com remoção de hífen em 1.227.029 linhas, zero formatos inválidos entre as preenchidas. Zeros iniciais preservados. O CEP fica fora da chave. |
| Produto e bandeira | Caixa alta e espaços simples deram zero alterações nos rótulos preenchidos. Sem agrupamento societário ou equivalência comercial de bandeiras. Gasolina comum e aditivada permanecem produtos distintos. |
| Data | Leitura de dd/mm/aaaa como data de calendário. AAAA-MM deriva da coleta e a chave do fato usa o dia inteiro. |
| Unidade | 26.677 observações de GNV, das quais 8.732 com R$ / m3 e 17.945 com R$ / m³. Ambas denominam reais por metro cúbico para o mesmo produto. As demais 1.200.352 são por litro. Candidatas BRL/m³ e BRL/L, com a grafia original disponível. |
| Município e UF | Rótulo original + UF, campos normalizados em memória, código IBGE vinculado, data da referência e estratégia rastreável. Zero mudanças de caixa/espaço em UF. |

A combinação CNPJ textual normalizado + produto + data completa + unidade física canônica apresentou 420.409, 384.208 e 422.412 chaves distintas, respectivamente. Zero colisões introduzidas, grupos duplicados ou grupos com preços conflitantes. As partições têm datas disjuntas verificadas, o que impede repetição dessa chave entre semestres. Há 9.114 chaves incompletas, todas no bloco vazio. O perfil integral de linha encontrou um único grupo exato com 9.114 registros e 9.113 excedentes. O resultado sustenta uma chave candidata para o recorte e preserva o original. [Perfil histórico das duplicatas](F02_3_DATA_PROFILING_REPORT.md)

## Competência e correção monetária

Nas 1.227.029 linhas não vazias, todas as datas são válidas e recebem uma das 18 taxas do BCB. Zero competências ANP sem referência, zero meses da referência sem observações, zero datas inválidas, zero duplicidades na referência. As 9.114 datas ausentes no total estrutural pertencem ao bloco vazio. As contagens mensais estão em `semester_audits.month_counts` nos respectivos semestres.

Para o preço de um mês t, propõe-se expressar o poder de compra em junho de 2026 (T) multiplicando o preço nominal pelo produto de (1 + taxa_k/100) dos meses em (t,T]. A taxa de t já corresponde à variação até t. O fator da base é o produto vazio, igual a 1. Para janeiro de 2025 entram 17 taxas, de fevereiro de 2025 a junho de 2026. A taxa de agosto de 2025 (−0,11%) multiplica por 0,9989 ao atravessar esse mês.

| Competência | IPCA mensal (%) | Fator para junho/2026 |
|---|---:|---:|
| 2025-01 | 0,16 | 1,076001909 |
| 2025-02 | 1,31 | 1,062088549 |
| 2025-03 | 0,56 | 1,056173975 |
| 2025-04 | 0,43 | 1,051651872 |
| 2025-05 | 0,26 | 1,048924667 |
| 2025-06 | 0,24 | 1,046413276 |
| 2025-07 | 0,26 | 1,043699656 |
| 2025-08 | -0,11 | 1,044848990 |
| 2025-09 | 0,48 | 1,039857673 |
| 2025-10 | 0,09 | 1,038922643 |
| 2025-11 | 0,18 | 1,037055942 |
| 2025-12 | 0,33 | 1,033644914 |
| 2026-01 | 0,33 | 1,030245105 |
| 2026-02 | 0,70 | 1,023083521 |
| 2026-03 | 0,88 | 1,014158922 |
| 2026-04 | 0,67 | 1,007409280 |
| 2026-05 | 0,58 | 1,001600000 |
| 2026-06 | 0,16 | 1,000000000 |

Os fatores integrais foram calculados com Decimal, precisão 100, e verificados individualmente por produto direto em aritmética racional exata. O arredondamento da tabela é de apresentação. Com valor fictício de R$ 100, janeiro/2025 resulta em R$ 107,60 na base e junho/2026 em R$ 100,00. De julho a setembro de 2025, a combinação da taxa negativa de agosto e +0,48% de setembro dá R$ 100,369472 antes da apresentação. O IPCA nacional expressa poder de compra geral e não mede inflação local ou a variação específica de cada combustível. Base, convenção mensal e arredondamento dependem de aprovação. [18 fatores, meses incluídos e exemplos sintéticos](../../reports/discovery/ipca_factors_exploratory.json)

## Composição da amostra e pareamento

Para GASOLINA comum em BRL/L, o ensaio comparou, nos 18 meses, a média de todas as observações com a média das médias municipais de igual peso, separadamente para Brasil, Nordeste e Ceará. Em janeiro de 2025 no Brasil foram 17.793 observações em 383 municípios, variando entre 1 e 859 por município. As médias foram R$ 6,1838/L e R$ 6,2039/L. A maior diferença absoluta mensal foi R$ 0,0377/L no Brasil (junho/2026), R$ 0,0532/L no Nordeste (julho/2025) e R$ 0,1199/L no Ceará (fevereiro/2025). Nesse mês cearense, as médias foram R$ 6,4075/L e R$ 6,5275/L. A escolha de pesos altera a pergunta respondida. Ambas descrevem a amostra e o volume de vendas é desconhecido.

Para ETANOL e GASOLINA comum por litro, 6.872 de 6.932 pares município–mês com pelo menos um dos dois produtos têm ambos. Outros 60 têm só gasolina. No mesmo município, posto e dia, há 268.098 pares completos, 55.248 apenas gasolina e 3.546 apenas etanol. A razão entre médias municipais mensais e a média das razões de pares posto–dia são estimandos distintos. Comparar o mesmo território e período, explicitar suporte, cobertura, denominador positivo e escolha de pareamento. A gasolina aditivada e as unidades de volume de GNV ficam fora desse ensaio. [54 comparações de ponderação e contagens de pares](../../reports/discovery/integration_metrics.json)
