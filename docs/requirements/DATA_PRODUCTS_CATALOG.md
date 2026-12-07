# Catálogo lógico dos cinco produtos

DEC035 aprova cinco famílias reutilizáveis. A unidade de consumo é o produto lógico identificado por versão e execução. Os contratos determinam as chaves e os campos. A publicação externa de qualquer derivado real depende de DEC038. [Contratos](DATA_CONTRACTS.md) · [Regras](BUSINESS_RULES.md)

| ID | Produto | Contrato | Pergunta | Grão e medidas | Insumos, uso e limites | Requisitos |
| --- | --- | --- | --- | --- | --- | --- |
| DP-01 | Integrated Fuel Prices | CD-008 | Quais preços foram pesquisados, em que unidade e quando, e qual sua origem? | Observação/representante com trilha até todas as ocorrências. Data, competência, CNPJ e chave, produto/unidade, venda nominal, taxa, fator, real de junho/2026, município/código, UF, região, bandeira, estados e proveniência. | ANP + geografia IBGE + IPCA SGS 433. Vínculos esquerdos e status por uso. Consumidores incluem DP-02 a DP-05. Dados individuais restritos. | RF-005 RF-006 RF-011 RF-015 RF-021 |
| DP-02 | Territorial Price Indicators | CD-010 | Como se distribuem os preços mensais por combustível e território? | Mês × produto × unidade × nível × território × medida × ponderação. Níveis município, UF, região e Brasil. Mostrar CE, NE e Brasil lado a lado. | DP-01 com preços nominais ou corrigidos. Média principal e média municipal complementar. Mediana, mínimo, máximo, Q1/Q3, IQR e desvio populacional sobre observações. Informar n, postos, municípios e dias, e baixo suporte por medida. | RF-016 RF-017 RF-020 |
| DP-03 | Market & Brand Indicators | CD-011 | Como variam preços e dispersão entre as bandeiras pesquisadas no mesmo recorte? | Mesmo grão territorial com bandeira literal. Média, mediana, quartis, IQR, desvio populacional, extremos e suporte por produto e unidade. | DP-01 com bandeira informada. Exibir nomes como informados e número de coletas. Participação de mercado por vendas e agrupamento societário exigiriam outras fontes. | RF-018 RF-020 |
| DP-04 | Ethanol–Gasoline Comparison | CD-012 | Qual a razão de preços nos mesmos postos/dias e como difere da comparação entre médias de um município? | Principal: média das razões dos pares completos. Complementar: razão das médias nominais por município-mês com ambos os produtos. Reportar universo e unidade BRL/L em cada lado. | DP-01, ETANOL e GASOLINA comum. Publicar n por produto, pares, órfãs, postos, municípios e datas de cobertura. Estimando adimensional ou percentual identificado. Restringir comparações a recortes comuns. | RF-019 RF-020 |
| DP-05 | Data Quality & Coverage | CD-013 | Quanto foi aproveitado, quais usos foram afetados e qual universo foi pesquisado? | Métrica de fonte/uso/regra e evento de execução. Dimensões por semestre, mês, UF e recortes aplicáveis, mantendo categoria sem informação. | Manifesto, registros extraídos, referências, histórico e validação de cargas. Entradas, aceitos, rejeitados, duplicatas, conflitos, campos ausentes, domínios, vínculos, outliers, suporte, cobertura, integridade, tempos e estados. Registrar incidências e IDs distintos. | RF-002 RF-006 RF-020 RF-024 RF-025 |

## Doze usos avaliados na descoberta

| Uso analítico | Produto de referência | Leitura do resultado |
|---|---|---|
| Histórico integrado | DP-01 | Rastrear observação, origem e estados. |
| Indicadores mensais por produto e unidade | DP-02 | Separar preços por litro e m³ e combustíveis distintos. |
| Indicadores municipais | DP-02 | Identificar município por código oficial e data do cadastro. |
| Indicadores estaduais | DP-02 | Comparar amostras das UFs com suporte. |
| Indicadores regionais e nacionais | DP-02 | Calcular a partir dos contribuintes de cada grão. |
| Ceará–Nordeste–Brasil | DP-02 | Informar a sobreposição entre os três recortes. |
| Comparações por bandeira | DP-03 | Usar grafias literais, universo e suporte. |
| Dispersão | DP-02, DP-03 | Comparar distribuições dentro do mesmo produto/unidade. |
| Histórico em valores reais | DP-01, DP-02 | Expressar a unidade em reais de junho/2026 e indicar deflator nacional. |
| Etanol–gasolina | DP-04 | Separar os dois estimandos e divulgar contagens de pareamento. |
| Cobertura amostral | DP-05 | Divulgar dias, meses, coletas, postos e municípios por recorte. |
| Relatório de qualidade | DP-05 | Reconciliar contagens e registrar tarefas e falhas. |

## Denominadores e leitura das medidas

Os indicadores de preços usam como numerador a soma dos preços canônicos elegíveis e como denominador a contagem de observações elegíveis da mesma medida, produto, unidade e recorte. Nas estatísticas de ordem, cada observação contribui uma vez. No complementar de peso municipal, calcular primeiro uma média por código municipal no grupo e depois dividir a soma dessas médias pelo número de municípios contribuintes. Informar n de observações e m de municípios. Nos cortes locais exigem-se os atributos geográficos correspondentes. No Brasil, a média principal pode incorporar observação ANP com UF ou município faltante se os demais campos do grão estiverem presentes. Expor essa diferença de cobertura em relação ao indicador municipal.

Em DP-04, formar pares por CNPJ válido e dia, com uma medida única em cada lado. O numerador individual é o preço nominal de ETANOL e o denominador é o preço de GASOLINA comum, ambos positivos em BRL/L. No complementar, agregar separadamente os preços elegíveis de cada produto por código municipal e mês, depois dividir as duas médias. Os dois produtos podem ter quantidades diferentes. Registrar total de observações sem contraparte por lado, postos, municípios e intervalo de datas. Distinguir incompatíveis para formar par de órfãs elegíveis. Para comparar preços reais ou relativos, manter identificados a base monetária e o estimando.

Cobertura municipal percentual usa códigos observados distintos sobre códigos IBGE distintos na mesma referência e no mesmo território. Percentuais de estabelecimentos existentes demandam cadastro de postos compatível, indisponível neste escopo. Em todas as tabelas indicar o universo da amostra e marcar baixo suporte segundo RB-016. Preço ponderado por volume vendido, margem, lucro e custo de aquisição ficam fora dos produtos. Valor de Compra está preservado na origem e omitido da camada analítica principal.
