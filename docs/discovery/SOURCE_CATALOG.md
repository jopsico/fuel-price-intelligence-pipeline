# Catálogo de fontes do FPIP

O proprietário selecionou as três fontes em DEC009 e aprovou a F02.2 e a F02.3 em 04/12/2026. A F02.4 confirmou os cinco hashes e mediu os vínculos no recorte. F02.4 e F02.5 aguardam revisão do proprietário. [Perfilamento](F02_3_DATA_PROFILING_REPORT.md) · [Manifesto](../../reports/discovery/acquisition_manifest.json) · [Integração e viabilidade](F02_4_INTEGRATION_FEASIBILITY_REPORT.md) · [Consolidação](F02_5_DISCOVERY_REPORT.md)

| Fonte | Escopo e formato | Evidência | Condição para aquisição |
|---|---|---|---|
| ANP | Combustíveis automotivos, 2025.1, 2025.2 e 2026.1. ZIP contendo um CSV por semestre. | Três arquivos manuais validados por CRC e SHA-256 local. HEAD histórico HTTP 403. | Uso local autorizado por DEC019. Acesso automatizado NOT VERIFIED. |
| IBGE | API de Localidades, cadastro nacional, JSON. | HTTP 200, 5.571 registros, 27 UFs e 5 regiões. | Corpo original preservado. Vigência histórica do cadastro a verificar. |
| BCB | SGS 433, IPCA Brasil, variação percentual mensal. | HTTP 200, 18 competências de 2025-01 a 2026-06, ordenadas e completas. | Corpo original preservado. Definição do mês-base reservada à análise futura. |

## ANP · Série Histórica de Preços de Combustíveis e de GLP

A seleção compreende os links da seção Combustíveis automotivos. O GLP P13 aparece em seção própria. O levantamento é semanal e amostral, com publicações semanais, mensais e semestrais conforme o metadado oficial. [Página de origem](https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/serie-historica-de-precos-de-combustiveis) · [Dicionário de dados](https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/arquivos/shpc/metadados-serie-historica-precos-combustiveis-1.pdf) · [Metodologia do levantamento](https://www.gov.br/anp/pt-br/assuntos/precos-e-defesa-da-concorrencia/precos/precos-revenda-e-de-distribuicao-combustiveis/informacoes-levantamento-de-precos-de-combustiveis)

| Rótulo oficial e período | URL direta | HEAD | Tempo até cabeçalhos |
|---|---|---:|---:|
| 1º semestre de 2025 (2025-01 a 2025-06) | [ca-2025-01.zip](https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/arquivos/shpc/dsas/ca/ca-2025-01.zip) | 403 | 238 ms |
| 2º semestre de 2025 (2025-07 a 2025-12) | [ca-2025-02.zip](https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/arquivos/shpc/dsas/ca/ca-2025-02.zip) | 403 | 257 ms |
| 1º semestre de 2026 (2026-01 a 2026-06) | [ca-2026-01.zip](https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/arquivos/shpc/dsas/ca/ca-2026-01.zip) | 403 | 246 ms |

Os três HEADs históricos terminaram nas respectivas URLs de entrada com página HTML de erro. Tamanhos, membros e CRC das cópias manuais constam no manifesto. O formato servido por HTTP permanece NOT VERIFIED. Nas cópias manuais, os 1.236.143 registros contêm 1.227.029 observações com conteúdo. As 419 chaves municipais correspondem ao IBGE com a inclusão de um alias documental em RS. Os termos do portal autorizam reprodução sem fins lucrativos com citação da fonte no seu âmbito. A aplicação da licença aos ZIPs e a publicação de derivados permanecem NOT VERIFIED. [Validação original](F02_1_SOURCE_VALIDATION_REPORT.md) · [Termos de uso da ANP](https://www.gov.br/anp/pt-br/acesso-a-informacao/termos-de-uso-privacidade-e-seguranca-1)

## IBGE · API de Localidades

O endpoint nacional retornou `id`, `nome`, `microrregiao` e `regiao-imediata`. Todos os registros tiveram UF e região recuperáveis usando as duas estruturas. Boa Esperança do Norte (5101837) tem `microrregiao` nula e resolve a UF pela região geográfica imediata. Fortaleza (2304400) consta como CE, Nordeste. A API retornada não expôs vigência por registro. Usar a Divisão Territorial Brasileira por ano como referência para examinar mudanças de nome, códigos e limites. [Endpoint consultado](https://servicodados.ibge.gov.br/api/v1/localidades/municipios) · [Códigos dos municípios](https://www.ibge.gov.br/explica/codigos-dos-municipios.php) · [Divisão Territorial Brasileira](https://www.ibge.gov.br/geociencias/organizacao-do-territorio/divisao-regional/23701-divisao-territorial)

`/estados`, `/regioes` e `/estados/23/municipios` ficam como caminhos complementares para conferência ou contingência. Na resposta observada, a hierarquia necessária já estava disponível. A documentação da API e os termos do portal retornaram 403 no cliente local. Licença da API e redistribuição de cópias e derivados permanecem NOT VERIFIED. Registrar IBGE, URL e data como atribuição provisória. [Documentação da API](https://servicodados.ibge.gov.br/api/docs/localidades) · [Termos do IBGE](https://www.ibge.gov.br/acesso-informacao/acoes-e-programas/politica-de-privacidade.html)

## BCB · SGS 433

A série é produzida pelo IBGE e disponibilizada pelo BCB. O JSON retornou os campos `data` (`dd/mm/aaaa`, dia 01) e `valor` (string decimal com ponto). As 18 competências estão completas, em ordem crescente e sem duplicatas ou valores ausentes/inválidos. A F02.4 verificou a associação de todas as observações elegíveis e 18 fatores compostos candidatos para junho/2026. O proprietário decidirá sobre a adoção do método. [Ficha SGS](https://www3.bcb.gov.br/sgspub/consultarmetadados/consultarMetadadosSeries.do?method=consultarMetadadosSeriesInternet&hdOidSerieSelecionada=433) · [Consulta do recorte](https://api.bcb.gov.br/dados/serie/bcdata.sgs.433/dados?formato=json&dataInicial=01%2F01%2F2025&dataFinal=30%2F06%2F2026) · [Metodologia do IPCA](https://www.ibge.gov.br/estatisticas/economicas/precos-e-custos/9256-indice-nacional-de-precos-ao-consumidor-amplo)

Os termos gerais do BCB admitem reprodução com integridade e citação de fonte. Licença específica da série e condições para publicar derivados permanecem NOT VERIFIED. Atribuir a produção ao IBGE e a disponibilização ao BCB/SGS 433. [Termos do BCB](https://www.bcb.gov.br/acessoinformacao/politicaprivacidade)
