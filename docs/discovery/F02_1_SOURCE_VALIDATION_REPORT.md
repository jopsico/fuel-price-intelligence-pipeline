# FPIP · F02.1 · Validação de fontes

**04/12/2026 · BLOCKED para conclusão operacional.** O IBGE retornou 5.571 registros e o SGS/BCB retornou as 18 competências de IPCA esperadas. A página da ANP listou os três ZIPs de combustíveis automotivos. Todos os testes `HEAD` dos arquivos retornaram HTTP 403. O acesso à fonte primária permanece **NOT VERIFIED** e impede recomendar a aquisição integral. O relatório pode ser revisado enquanto o acesso é esclarecido.

## Aprovação da F02.0 e decisões formalizadas

O proprietário aprovou formalmente a F02.0 em 04/12/2026 e autorizou a F02.1. Permanecem como evidência histórica os 208 itens curriculares, 239 IDs, 17 requisitos oficiais e os resultados da reconciliação (9 PASS, 0 FAIL, 2 NOT VERIFIED). A verificação das regras com Git nativo e a seleção de interpretador do terminal integrado ficaram para F05. [Reconciliação da F02.0](F02_0_REVIEW_RECONCILIATION.md)

Foram formalizados os formatos CSV, JSON e Parquet (DEC008), a seleção condicional de ANP, IBGE e BCB (DEC009), o custo de R$ 0 (DEC010), o foco Ceará e Nordeste em escopo nacional (DEC011), o período janeiro/2025 a junho/2026 (DEC012), o README bilíngue e os documentos internos em português (DEC014), as modalidades acadêmicas A/B/C (DEC015), as evidências de execução (DEC016), a revisão de privacidade (DEC017) e a preferência por Python 3.13.2 condicionada à compatibilidade na F05 (DEC018). [Registro de decisões](../DECISIONS.md)

## Ambiente e método

PowerShell em Windows 11 e CPython 3.13.2 por caminho absoluto, com `-I -B`. Foram usadas bibliotecas padrão `urllib.request`, `json`, `html.parser`, `datetime` e `time`. A saída de rede foi autorizada para as consultas oficiais. Usaram-se HTTPS, validação padrão de certificados, timeout de 18 s por operação de rede e leitura em memória limitada a 3.000.000 bytes nas consultas principais de ANP e IBGE e 65.536 bytes para o BCB. A ficha pública do SGS foi aberta com a sessão anônima criada pelo próprio serviço e os dois quadros da ficha foram lidos. As respostas integrais das APIs não foram persistidas.

Os horários abaixo estão em Fortaleza (UTC−03:00). Tempos até cabeçalhos incluem conexão e negociação TLS quando aplicável. O tempo total por consulta de API inclui a leitura do corpo e exclui a análise. O JSON guarda os horários UTC, URLs, cabeçalhos, falhas e resumos observados. [Registro técnico](../../reports/discovery/source_validation.json)

## ANP · Combustíveis automotivos

A página oficial respondeu HTTP 200 (`text/html;charset=utf-8`) às 17:05:05. A leitura levou 1.044 ms, com cabeçalhos em 242 ms. Foram selecionados os links do bloco “Combustíveis automotivos”, sob os dados semanais agrupados por semestre. O portal declara arquivos CSV e os links publicados têm extensão .zip. O nome esperado abaixo é o último segmento da URL. [Página de origem](https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/serie-historica-de-precos-de-combustiveis)

| Rótulo da ANP e recorte declarado | URL direta publicada e URL final do HEAD | HTTP | Tempo |
|---|---|---:|---:|
| 1º semestre de 2025 (2025-01 a 2025-06) | [ca-2025-01.zip](https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/arquivos/shpc/dsas/ca/ca-2025-01.zip) | 403 | 238 ms |
| 2º semestre de 2025 (2025-07 a 2025-12) | [ca-2025-02.zip](https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/arquivos/shpc/dsas/ca/ca-2025-02.zip) | 403 | 257 ms |
| 1º semestre de 2026 (2026-01 a 2026-06) | [ca-2026-01.zip](https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/arquivos/shpc/dsas/ca/ca-2026-01.zip) | 403 | 246 ms |

Nos três HEADs, realizados às 17:05:18, não houve redirecionamento. O 403 devolveu `text/html; charset=iso-8859-1`; Content-Length, Last-Modified, ETag e Content-Disposition não vieram na resposta. O HTML é a representação do erro. O tamanho por arquivo e o total são **NOT VERIFIED**. O código recebido não identifica por si só a origem da restrição ou a política específica para HEAD. A sondagem respeitou a negativa de acesso e encerrou as consultas aos ZIPs, sem GET, Range ou leitura do corpo dos arquivos.

O dicionário da ANP declara pesquisa semanal contratada, publicação semanal, mensal e semestral e grão por revenda, produto e data da coleta. Entre os campos declarados estão UF, município, CNPJ, endereço, produto, data, preço de venda, unidade e bandeira. O valor de compra pertence ao histórico e a coleta correspondente foi encerrada em agosto de 2020. A pesquisa de automotivos contempla gasolina C comum e aditivada, etanol hidratado, diesel B S500 e S10 e GNV. Líquidos são cotados por litro e GNV por metro cúbico, segundo a referência de unidades da ANP. Os códigos de unidade e produtos efetivamente presentes nos ZIPs ainda precisam de verificação. [Dicionário](https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/arquivos/shpc/metadados-serie-historica-precos-combustiveis-1.pdf) · [Produtos](https://www.gov.br/anp/pt-br/acesso-a-informacao/perguntas-frequentes/precos-e-defesa-da-concorrencia/precos) · [Unidades](https://www.gov.br/anp/pt-br/assuntos/distribuicao-e-revenda/revendedor/arquivos/arq-rev/placa-valores-tributos-65x50cm-horizontal-v16-03-placa2.pdf/@@download/file)

A ANP descreve pesquisa amostral em 459 localidades, selecionadas por critérios econômicos, em todas as UFs. As revendas observadas variam e a coleta se concentra nos primeiros dias úteis da semana. Publicações tendem a sair às sextas, com ajustes por feriados. A cobertura nacional do projeto, portanto, será analítica sobre a amostra disponível. Uma média de postos do projeto pode diferir das médias ponderadas oficiais. Integridade, SHA-256, schemas internos, codificação, datas observadas e volume serão medidos somente após acesso e autorização da aquisição e do perfilamento. [Metodologia](https://www.gov.br/anp/pt-br/assuntos/precos-e-defesa-da-concorrencia/precos/precos-revenda-e-de-distribuicao-combustiveis/informacoes-levantamento-de-precos-de-combustiveis) · [Série de agregados da ANP](https://www.gov.br/anp/pt-br/assuntos/precos-e-defesa-da-concorrencia/precos/precos-revenda-e-de-distribuicao-combustiveis/serie-historica-do-levantamento-de-precos)

## IBGE · API de Localidades

Às 17:05:05, o endpoint nacional devolveu HTTP 200 e `application/json; charset=utf-8`. Os cabeçalhos chegaram em 221 ms e a leitura de 2.470.039 bytes terminou em 494 ms. O JSON é um array de **5.571 objetos**, cada um com `id`, `nome`, `microrregiao` e `regiao-imediata`. Todos os IDs são inteiros e únicos e todos os nomes são preenchidos. Foram encontradas 27 UFs, cinco regiões, 184 registros do Ceará (UF 23) e Fortaleza (2304400, CE, Nordeste). [Endpoint consultado](https://servicodados.ibge.gov.br/api/v1/localidades/municipios)

A UF está aninhada em `microrregiao.mesorregiao.UF` ou em `regiao-imediata.regiao-intermediaria.UF`. Boa Esperança do Norte (5101837) tem `microrregiao` nula e foi resolvida pelo segundo caminho. Todos os registros tiveram UF e região recuperáveis e não houve divergência de UF onde os dois caminhos estavam disponíveis. Em UF, `regiao` traz ID, sigla e nome. Brasil é o nível lógico nacional do endpoint. `/estados`, `/regioes` e `/estados/23/municipios` permanecem complementares para conferência, sem necessidade de chamadas adicionais para o enriquecimento observado.

O JSON inspecionado não incluiu vigência por registro e a resposta não trouxe Last-Modified ou ETag. A tabela oficial registra mudanças de nomes e códigos e o IBGE disponibiliza a DTB por ano. A correspondência histórica por município e UF, a normalização de grafias e as divergências territoriais ficam para F02.4. A documentação da API e a página dos termos devolveram HTTP 403 no cliente local. [Códigos IBGE](https://www.ibge.gov.br/explica/codigos-dos-municipios.php) · [DTB](https://www.ibge.gov.br/geociencias/organizacao-do-territorio/divisao-regional/23701-divisao-territorial) · [Documentação](https://servicodados.ibge.gov.br/api/docs/localidades)

## BCB · SGS 433

A ficha oficial, consultada às 17:06:21, confirmou **Índice Nacional de Preços ao Consumidor Amplo (IPCA)**, código **433**, produzido pelo IBGE e disponibilizado pelo Banco Central no SGS. A periodicidade é mensal, e cada valor é a variação percentual do índice no mês. A série é nacional e resulta de uma cesta de consumo familiar em áreas cobertas pelo SNIPC. Seu uso como deflator comum é uma escolha metodológica futura e não mede inflação específica de cada município ou de cada combustível. [Ficha oficial](https://www3.bcb.gov.br/sgspub/consultarmetadados/consultarMetadadosSeries.do?method=consultarMetadadosSeriesInternet&hdOidSerieSelecionada=433) · [Metodologia do IBGE](https://www.ibge.gov.br/estatisticas/economicas/precos-e-custos/9256-indice-nacional-de-precos-ao-consumidor-amplo)

O GET com `formato=json`, `dataInicial=01/01/2025` e `dataFinal=30/06/2026` retornou HTTP 200, `application/json; charset=utf-8`, Content-Length de 668 bytes e ETag fraco. A leitura levou 428 ms às 17:05:05. Foram encontrados **18 registros válidos**, em ordem crescente, de janeiro de 2025 a junho de 2026. `data` vem como string `dd/mm/aaaa` no dia 01. `valor` vem como texto decimal com ponto, potencialmente com sinal. A comparação com o calendário esperado apontou zero meses ausentes, duplicados ou fora do recorte e zero valores ausentes ou inválidos na validação sintática. [Consulta SGS](https://api.bcb.gov.br/dados/serie/bcdata.sgs.433/dados?formato=json&dataInicial=01%2F01%2F2025&dataFinal=30%2F06%2F2026)

O valor mensal é taxa e não índice acumulado. Na análise futura, documentar mês-base e acumular fatores `1 + taxa/100` de forma composta para expressar preços em uma base comparável. [Ficha oficial](https://www3.bcb.gov.br/sgspub/consultarmetadados/consultarMetadadosSeries.do?method=consultarMetadadosSeriesInternet&hdOidSerieSelecionada=433)

## Licenciamento e atribuição

| Fonte | Uso e reprodução encontrados em documento oficial | Redistribuição e derivados no FPIP |
|---|---|---|
| ANP | Portal público. Termos gerais permitem reprodução sem fins lucrativos com citação clara, preferencialmente com link. O rodapé da página indica CC BY-ND 3.0 para o conteúdo do portal. | Aplicação dessa licença aos três ZIPs e permissão de distribuição de derivados: NOT VERIFIED. Os termos gerais não estabelecem autorização inequívoca para esses casos. Creditar ANP/SDC, título, URL e data. |
| IBGE | Endpoint público com acesso sem credenciais. Os termos gerais foram identificados, mas a consulta direta a eles e à documentação da API recebeu 403. | Licença específica, autorização para reutilização/redistribuição de cópias e derivados e atribuição contratual: NOT VERIFIED. Creditar provisoriamente IBGE, serviço, endpoint e data. |
| BCB | Termos gerais dos serviços digitais admitem reprodução total ou parcial com integridade e citação da fonte. A ficha 433 identifica o IBGE como produtor. | Licença específica da série e permissão de publicar derivados: NOT VERIFIED. Os termos gerais apoiam a reprodução fiel e atribuída no seu âmbito, sem comprovar uma licença própria da série. Creditar IBGE e BCB/SGS 433. |

Foram consultados os termos do portal da ANP e seu dicionário, o índice institucional dos termos do IBGE, a ficha e o catálogo/FAQ do BCB. O rótulo ODbL de outras séries do catálogo não foi transferido para a série 433. A abordagem provisória para o repositório é publicar, em fase autorizada, documentação e meios de reproduzir a aquisição diretamente da fonte oficial, com atribuição, e manter cópias integrais e derivados de licença incerta fora da publicação. [Termos ANP](https://www.gov.br/anp/pt-br/acesso-a-informacao/termos-de-uso-privacidade-e-seguranca-1) · [Termos IBGE](https://www.ibge.gov.br/acesso-informacao/acoes-e-programas/politica-de-privacidade.html) · [Termos BCB](https://www.bcb.gov.br/acessoinformacao/politicaprivacidade) · [FAQ de dados abertos do BCB](https://dadosabertos.bcb.gov.br/pages/perguntas-frequentes)

## Riscos, viabilidade e recomendação para F02.2

- **ANP.** O 403 nos três HEADs impede provar aquisição automatizável da fonte primária. Solicitar orientação da ANP para uma forma oficial e permitida de acesso aos três semestres. Após resolver a restrição e obter autorização da fase, registrar fonte, redirecionamentos, tamanho, hashes e teste de integridade por ZIP antes do perfilamento. O limiar acadêmico de 10.000 linhas só poderá ser demonstrado com os dados adquiridos.
- **IBGE.** O endpoint nacional é suficiente para o enriquecimento observado. Na aquisição autorizada, registrar data e versão observada do cadastro e testar a alternativa geográfica. Não inferir que o cadastro atual representa todos os meses de 2025–2026.
- **BCB.** A consulta reproduzível usa datas explícitas e as 18 competências verificadas. Registrar a versão observada da resposta e validar novamente calendário, sinal e separador decimal. Definir mês-base antes de derivar preços reais.
- **Publicação.** Confirmar licenças, atribuição e regras para derivados por fonte e aplicar DEC017. A decisão de publicação é distinta da permissão de consulta.

**Recomendação:** manter F02.2 pendente até esclarecer o acesso oficial aos ZIPs da ANP. A aquisição futura deve começar com verificação de integridade e um manifesto de proveniência, mediante autorização do proprietário.

## Comandos e arquivos

- `Get-Content -Raw -Encoding UTF8`, `rg` e `Get-FileHash` para ler documentos e verificar o manifesto e os originais.
- `& "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe" -I -B -` com programa via entrada padrão. Usou-se `urllib.request.Request` e `urlopen(..., timeout=18)`, três GETs de fonte, três HEADs de ZIP e consultas documentais oficiais. A primeira execução interrompeu a agregação IBGE com TypeError local entre booleano e dicionário. A agregação foi corrigida e as consultas principais foram repetidas uma vez. O registro contém os resultados dessa execução.
- A pesquisa documental do navegador de consulta verificou a documentação e os termos vinculados abaixo. Não foi utilizada para tentar recuperar os ZIPs após o 403.
- Arquivos criados: `docs/discovery/F02_1_SOURCE_VALIDATION_REPORT.md` e `reports/discovery/source_validation.json`.
- Arquivos modificados: `README.md`, `docs/DECISIONS.md`, `docs/PROJECT_STATUS.md`, `docs/PROJECT_CONTEXT.md`, `docs/ENVIRONMENT.md`, `docs/ROADMAP.md`, `docs/ACADEMIC_REQUIREMENTS.md`, `docs/COURSE_CHECKLIST.md`, `docs/TRACEABILITY_MATRIX.md` e `docs/discovery/SOURCE_CATALOG.md`.

## Critérios de aceitação

| ID | Resultado | Evidência |
|---|---|---|
| AC01 | PASS | Aprovação da F02.0 em 04/12/2026 no status do projeto. |
| AC02 | PASS | DEC008–012 e DEC014–018 formalizadas com suas condições. |
| AC03 | PASS | Página oficial da ANP consultada, HTTP 200, seção e documentação identificadas. |
| AC04 | PASS | Três períodos e links extraídos da seção de combustíveis automotivos. |
| AC05 | NOT VERIFIED | URLs identificadas e sondadas. HEAD 403 para os três ZIPs, sem prova de acesso ao arquivo. |
| AC06 | PASS | Respostas HEAD, tempos, tipo HTML do erro e ausência de cabeçalhos anotados. |
| AC07 | PASS | GET nacional do IBGE retornou 200. |
| AC08 | PASS | JSON analisado e 5.571 objetos conferidos. |
| AC09 | PASS | Campos e duas rotas geográficas aninhadas verificadas. |
| AC10 | PASS | UF 23 e Fortaleza 2304400 encontradas. |
| AC11 | PASS | Ficha SGS confirma código 433, origem IBGE, periodicidade e unidade. |
| AC12 | PASS | GET parametrizado do SGS retornou 200. |
| AC13 | PASS | JSON analisado, tipos e formatos verificados. |
| AC14 | PASS | 18 competências únicas de 2025-01 a 2026-06. |
| AC15 | PASS | Investigação dos termos das três instituições registrada. Licenças específicas permanecem NOT VERIFIED. |
| AC16 | PASS | Riscos de acesso, vigência, redistribuição e interpretação documentados. |
| AC17 | PASS | Evidências HTTP e validações reunidas no JSON. |
| AC18 | PASS | As sondagens dos ZIPs usaram apenas HEAD. |
| AC19 | PASS | Entregas limitadas à documentação e metadados. |
| AC20 | PASS | Relatório e catálogo atualizados. |

**Total: 19 PASS, 0 FAIL, 1 NOT VERIFIED.** O único critério pendente é operacional e afeta a fonte primária. **F02.1 permanece BLOCKED**, à espera de confirmação de acesso permitido à ANP.

## Referências oficiais e termos

Consultas em 04/12/2026. Os resultados HTTP do cliente constam no JSON de evidências. Links com restrição observada são mantidos para rastreabilidade.

- [Página da série e links semestrais](https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/serie-historica-de-precos-de-combustiveis)
- [Dicionário de dados da ANP](https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/arquivos/shpc/metadados-serie-historica-precos-combustiveis-1.pdf)
- [Metodologia do levantamento](https://www.gov.br/anp/pt-br/assuntos/precos-e-defesa-da-concorrencia/precos/precos-revenda-e-de-distribuicao-combustiveis/informacoes-levantamento-de-precos-de-combustiveis)
- [Produtos pesquisados](https://www.gov.br/anp/pt-br/acesso-a-informacao/perguntas-frequentes/precos-e-defesa-da-concorrencia/precos)
- [Modelo de placa de preços e unidades da ANP](https://www.gov.br/anp/pt-br/assuntos/distribuicao-e-revenda/revendedor/arquivos/arq-rev/placa-valores-tributos-65x50cm-horizontal-v16-03-placa2.pdf/@@download/file)
- [Termos do portal da ANP](https://www.gov.br/anp/pt-br/acesso-a-informacao/termos-de-uso-privacidade-e-seguranca-1)
- [CC BY-ND 3.0 indicada no rodapé](https://creativecommons.org/licenses/by-nd/3.0/deed.pt_BR)
- [Endpoint nacional do IBGE](https://servicodados.ibge.gov.br/api/v1/localidades/municipios)
- [Documentação da API de Localidades](https://servicodados.ibge.gov.br/api/docs/localidades)
- [Códigos dos municípios do IBGE](https://www.ibge.gov.br/explica/codigos-dos-municipios.php)
- [Divisão Territorial Brasileira](https://www.ibge.gov.br/geociencias/organizacao-do-territorio/divisao-regional/23701-divisao-territorial)
- [Termos gerais do IBGE](https://www.ibge.gov.br/acesso-informacao/acoes-e-programas/politica-de-privacidade.html)
- [Ficha do SGS 433](https://www3.bcb.gov.br/sgspub/consultarmetadados/consultarMetadadosSeries.do?method=consultarMetadadosSeriesInternet&hdOidSerieSelecionada=433)
- [Consulta API do SGS 433](https://api.bcb.gov.br/dados/serie/bcdata.sgs.433/dados?formato=json&dataInicial=01%2F01%2F2025&dataFinal=30%2F06%2F2026)
- [Metodologia do IPCA pelo IBGE](https://www.ibge.gov.br/estatisticas/economicas/precos-e-custos/9256-indice-nacional-de-precos-ao-consumidor-amplo)
- [Termos de uso do BCB](https://www.bcb.gov.br/acessoinformacao/politicaprivacidade)
- [FAQ do Portal de Dados Abertos do BCB](https://dadosabertos.bcb.gov.br/pages/perguntas-frequentes)
