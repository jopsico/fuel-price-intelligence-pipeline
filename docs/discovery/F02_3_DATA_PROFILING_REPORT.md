# FPIP · F02.3 · Perfilamento e qualidade exploratória

**04/12/2026 · READY FOR REVIEW.** O proprietário aprovou a F02.2 e autorizou este perfilamento em 04/12/2026. Os cinco SHA-256 coincidiram com o manifesto. A ANP forneceu **1.236.143 registros estruturalmente válidos**. O IBGE retornou 5.571 registros no snapshot, e o BCB tem 18 competências. A F02.4 permanece pendente de autorização.

[Perfil ANP](../../reports/discovery/anp_profile.json) · [Perfil IBGE](../../reports/discovery/ibge_profile.json) · [Perfil BCB](../../reports/discovery/bcb_profile.json) · [Resumo e integridade](../../reports/discovery/profiling_summary.json)

## Ambiente, integridade e método

O perfilador leu os snapshots em Windows com Python 3.13.2, usando biblioteca padrão. Cada entrada passou por SHA-256 e tamanho antes de ser perfilada. Os CSVs foram lidos diretamente dos ZIPs. O CRC foi checado implicitamente pela leitura integral do membro e registrado nos metadados. Com `csv.reader(strict=True)`, cada registro lógico é separado do cabeçalho e validado quanto à largura. Hashes foram conferidos novamente ao final. [Manifesto de aquisição](../../reports/discovery/acquisition_manifest.json)

O perfil usa todas as observações estruturalmente válidas. Preços são convertidos em Decimal apenas em memória. Quantis usam interpolação linear entre posições (tipo 7), com histogramas exatos de valores observados. O desvio é populacional. O IQR sinaliza extremos dentro de cada grupo de preço e um sinal não comprova erro. A decisão de incluir, revisar ou excluir registros cabe a uma fase posterior.

## ANP · características físicas e volume

| Semestre | CSV no ZIP | ZIP (bytes) | CSV (bytes) | Comp./descomp.¹ | Linhas físicas | Registros CSV | Válidos | Malformados |
|---|---|---|---|---|---|---|---|---|
| 2025.1 | Preços semestrais - AUTOMOTIVOS_2025.01.csv | 8.176.445 | 71.902.526 | 11,37% | 429.524 | 429.523 | 429.523 | 0 |
| 2025.2 | Preços semestrais - AUTOMOTIVOS_2025.02.csv | 17.314.933 | 63.739.783 | 27,16% | 384.209 | 384.208 | 384.208 | 0 |
| 2026.1 | Preços semestrais - AUTOMOTIVOS_2026_01.csv | 8.263.854 | 72.106.788 | 11,46% | 422.413 | 422.412 | 422.412 | 0 |

¹ Tamanho comprimido do membro após divisão pelo tamanho descompactado. Os registros excluem o cabeçalho. As linhas físicas são uma verificação independente de estrutura e não fundamentam o total. Volume descompactado dos três CSVs **207.749.097 bytes (198,12 MiB)**. Entre os registros estruturais, 9.114 têm os 16 campos vazios. As 1.227.029 linhas não vazias excedem o requisito acadêmico de 10.000 registros (REQ-011). O resultado demonstra volume disponível no snapshot. A execução definitiva da extração e suas contagens seguem PENDING. [Requisito acadêmico](../ACADEMIC_REQUIREMENTS.md)

| Semestre | Membros | Codec de leitura | UTF-8 estrito | CP1252 estrito | BOM UTF-8 | Delimitador | Citações e finais de linha | Casas decimais observadas |
|---|---|---|---|---|---|---|---|---|
| 2025.1 | 1 | utf-8-sig | true | false | Sim | ponto e vírgula | " configurado; 11.142 bytes de aspas; CRLF 429.524, LF 0 | decimal_virgula 420.409 |
| 2025.2 | 1 | utf-8-sig | true | false | Sim | ponto e vírgula | " configurado; 9.390 bytes de aspas; CRLF 384.209, LF 0 | decimal_virgula 383.955, inteiro 253 |
| 2026.1 | 1 | utf-8-sig | true | false | Sim | ponto e vírgula | " configurado; 11.326 bytes de aspas; CRLF 422.413, LF 0 | decimal_virgula 422.114, inteiro 298 |

A seleção de codec privilegia UTF-8 estrito, depois CP1252 estrito e por fim Latin-1 para inspeção byte a byte. Em arquivos legados, decodificar com sucesso não identifica sozinho a codificação original. Bytes não ASCII, ocorrências no intervalo 0x80–0x9F, controles e caractere de substituição aparecem nos perfis. O parser usou aspas duplas e escape por duplicação de aspas. Foram encontrados 0 valores preenchidos contendo pelo menos um caractere de controle ou invisível segundo o padrão do script.

### Por que 2025.2 ocupa mais no ZIP

| Semestre | Registros | CSV (bytes) | Bytes médios por registro² | Membro comprimido | DEFLATE nível 6 comum |
|---|---|---|---|---|---|
| 2025.1 | 429.523 | 71.902.526 | 167,40 | 8.176.261 | 7.986.148 |
| 2025.2 | 384.208 | 63.739.783 | 165,90 | 17.314.675 | 17.315.343 |
| 2026.1 | 422.412 | 72.106.788 | 170,70 | 8.263.596 | 8.263.891 |

² Inclui a contribuição residual do cabeçalho e das quebras de linha, dividida pelos registros do parser. 2025.2 ocupa 2,12 vezes o ZIP de 2025.1 e 2,10 vezes o de 2026.1. O teste aplica DEFLATE nível 6 aos bytes integrais de cada CSV com os mesmos parâmetros, sem persistir a recompressão. Sob esse controle, 2025.2 fica 2,17 vezes maior que 2025.1 e 2,10 vezes maior que 2026.1. 2025.2 tem menos linhas e menos bytes descompactados, mas seus dados, na ordem original, comprimem pior. Em 2025.2, 384.202 de 384.207 pares adjacentes repetem o produto, e nenhum repete o CNPJ. Nos outros semestres, cerca de 73% repetem CNPJ e menos de 1% repetem produto. Esse contraste confirma um padrão de ordenação diferente, compatível com menor redundância local entre estabelecimentos em 2025.2. A contribuição isolada da ordenação não foi medida. O teste de recompressão sem as 9.114 linhas vazias de 2025.1 reduziu o resultado em 1.064 bytes. A diferença de tamanho persistiu. Os parâmetros originais usados pela ANP são desconhecidos.

## Schema, cobertura e domínios da ANP

| Semestre | Colunas | UFs | Pares município/UF | Produtos distintos | Unidades distintas |
|---|---|---|---|---|---|
| 2025.1 | 16 | 27 | 409 | 6 | 2 |
| 2025.2 | 16 | 27 | 414 | 6 | 2 |
| 2026.1 | 16 | 27 | 417 | 6 | 2 |

A ordem observada das colunas foi `Regiao - Sigla`, `Estado - Sigla`, `Municipio`, `Revenda`, `CNPJ da Revenda`, `Nome da Rua`, `Numero Rua`, `Complemento`, `Bairro`, `Cep`, `Produto`, `Data da Coleta`, `Valor de Venda`, `Valor de Compra`, `Unidade de Medida`, `Bandeira`. Os três cabeçalhos têm os mesmos nomes e ordem e o parser entrega texto. Em 2025.2 o CNPJ veio com 14 dígitos sem pontuação e a unidade de GNV veio como R$ / m3. Nos demais, os CNPJs preenchidos são pontuados com espaços nas bordas e o GNV usa R$ / m³. A venda é representada com vírgula decimal ou, em 2025.2 e 2026.1, também como inteiro textual. As diferenças de preenchimento por campo estão em `schema_comparison`. O dicionário liga os tipos candidatos às representações observadas. [Dicionário preliminar](DATA_DICTIONARY_DRAFT.md)

| Semestre | Produto | Unidade de Medida | Bandeira | Regiao - Sigla | Estado - Sigla |
|---|---|---|---|---|---|
| 2025.1 | (vazio) 9.114, DIESEL 45.771, DIESEL S10 76.134, ETANOL 92.598, GASOLINA 110.818, GASOLINA ADITIVADA 85.580, GNV 9.508 | (vazio) 9.114, R$ / litro 410.901, R$ / m³ 9.508 | 47 categorias | (vazio) 9.114, CO 32.876, N 28.003, NE 83.107, S 73.531, SE 202.892 | 28 categorias |
| 2025.2 | DIESEL 40.198, DIESEL S10 68.407, ETANOL 85.155, GASOLINA 101.605, GASOLINA ADITIVADA 80.111, GNV 8.732 | R$ / litro 375.476, R$ / m3 8.732 | 48 categorias | CO 29.974, N 27.037, NE 69.261, S 71.321, SE 186.615 | 27 categorias |
| 2026.1 | DIESEL 45.814, DIESEL S10 77.116, ETANOL 93.891, GASOLINA 110.923, GASOLINA ADITIVADA 86.231, GNV 8.437 | R$ / litro 413.975, R$ / m³ 8.437 | 47 categorias | CO 32.592, N 25.096, NE 85.735, S 74.373, SE 204.616 | 27 categorias |

O vetor de distribuição do perfil tem contagens conjuntas por mês, UF, município, produto e unidade, permitindo marginais consistentes. Os domínios categóricos usam rótulos originais. Grupos potencialmente equivalentes, detectados por caixa, acentuação e espaços, permanecem separados. O relatório não contém endereços, CNPJs ou nomes individuais de revendas. [Contagens e domínios](../../reports/discovery/anp_profile.json)

### Datas e contagens mensais

| Semestre | Menor | Maior | Dias distintos | Válidas | Ausentes | Inválidas | Fora do semestre |
|---|---|---|---|---|---|---|---|
| 2025.1 | 2025-01-01 | 2025-06-30 | 136 | 420.409 | 9.114 | 0 | 0 |
| 2025.2 | 2025-07-01 | 2025-12-31 | 138 | 384.208 | 0 | 0 | 0 |
| 2026.1 | 2026-01-01 | 2026-06-30 | 136 | 422.412 | 0 | 0 | 0 |

| Semestre | Mês | Registros |
|---|---|---|
| 2025.1 | 2025-01 | 67.816 |
| 2025.1 | 2025-02 | 64.506 |
| 2025.1 | 2025-03 | 75.265 |
| 2025.1 | 2025-04 | 72.244 |
| 2025.1 | 2025-05 | 68.239 |
| 2025.1 | 2025-06 | 72.339 |
| 2025.1 | sem data válida | 9.114 |
| 2025.2 | 2025-07 | 65.316 |
| 2025.2 | 2025-08 | 53.922 |
| 2025.2 | 2025-09 | 64.268 |
| 2025.2 | 2025-10 | 62.859 |
| 2025.2 | 2025-11 | 62.263 |
| 2025.2 | 2025-12 | 75.580 |
| 2026.1 | 2026-01 | 65.659 |
| 2026.1 | 2026-02 | 65.014 |
| 2026.1 | 2026-03 | 77.163 |
| 2026.1 | 2026-04 | 70.078 |
| 2026.1 | 2026-05 | 66.623 |
| 2026.1 | 2026-06 | 77.875 |

As datas são interpretadas no formato dd/mm/aaaa. Dias sem observações no snapshot não demonstram falha do programa amostral semanal da ANP. Sobreposição de dia entre semestres **0** (comparação de pares de arquivos).

## Ausências, identificadores e duplicidades

| Campo | 2025.1 vazio / espaços / % | 2025.2 vazio / espaços / % | 2026.1 vazio / espaços / % |
|---|---|---|---|
| Regiao - Sigla | 9.114 / 0 / 2,122% | 0 / 0 / 0,000% | 0 / 0 / 0,000% |
| Estado - Sigla | 9.114 / 0 / 2,122% | 0 / 0 / 0,000% | 0 / 0 / 0,000% |
| Municipio | 9.114 / 0 / 2,122% | 0 / 0 / 0,000% | 0 / 0 / 0,000% |
| Revenda | 9.114 / 0 / 2,122% | 0 / 0 / 0,000% | 0 / 0 / 0,000% |
| CNPJ da Revenda | 9.114 / 0 / 2,122% | 0 / 0 / 0,000% | 0 / 0 / 0,000% |
| Nome da Rua | 9.114 / 0 / 2,122% | 0 / 0 / 0,000% | 0 / 0 / 0,000% |
| Numero Rua | 9.172 / 0 / 2,135% | 24 / 0 / 0,006% | 6 / 0 / 0,001% |
| Complemento | 332.908 / 152 / 77,542% | 297.501 / 162 / 77,474% | 326.253 / 260 / 77,297% |
| Bairro | 9.976 / 0 / 2,323% | 662 / 0 / 0,172% | 728 / 0 / 0,172% |
| Cep | 9.114 / 0 / 2,122% | 0 / 0 / 0,000% | 0 / 0 / 0,000% |
| Produto | 9.114 / 0 / 2,122% | 0 / 0 / 0,000% | 0 / 0 / 0,000% |
| Data da Coleta | 9.114 / 0 / 2,122% | 0 / 0 / 0,000% | 0 / 0 / 0,000% |
| Valor de Venda | 9.114 / 0 / 2,122% | 0 / 0 / 0,000% | 0 / 0 / 0,000% |
| Valor de Compra | 429.523 / 0 / 100,000% | 384.208 / 0 / 100,000% | 422.412 / 0 / 100,000% |
| Unidade de Medida | 9.114 / 0 / 2,122% | 0 / 0 / 0,000% | 0 / 0 / 0,000% |
| Bandeira | 9.114 / 0 / 2,122% | 0 / 0 / 0,000% | 0 / 0 / 0,000% |

No CSV de 2025.1, as 9.114 linhas totalmente vazias formam um bloco contínuo no fim (registros CSV 420.411 a 429.524, contando o cabeçalho). Elas explicam a maior parte dos vazios em campos essenciais e todo o grupo de linhas idênticas. O denominador é o número de registros estruturalmente válidos de cada arquivo. Os preenchidos, a cardinalidade e os possíveis marcadores textuais estão no perfil. Hífen, zero e outros marcadores foram contados apenas como candidatos, sem convertê-los em nulos.

| Semestre | CNPJ · formato | CNPJ · DV incompatível | CNPJ · zero inicial | CEP · formato | CEP · zero inicial | Número de rua · padrões |
|---|---|---|---|---|---|---|
| 2025.1 | formatado 420.409 | 0 | 250.825 | formatado 420.409 | 42.694 | digitos 365.426, texto_sem_digitos 49.131, texto_com_digitos 5.794 |
| 2025.2 | 14_digitos 384.208 | 0 | 231.399 | formatado 384.208 | 43.214 | digitos 329.154, texto_sem_digitos 41.240, texto_com_digitos 13.790 |
| 2026.1 | formatado 422.412 | 0 | 227.887 | formatado 422.412 | 42.841 | digitos 371.041, texto_sem_digitos 45.663, texto_com_digitos 5.702 |

O CNPJ foi mantido como texto e avaliado por formato e dígitos verificadores numéricos do período. Ordem, espaços, caracteres incomuns, CEP, nome da revenda, logradouro, número, complemento e bairro têm padrões ou ocorrências agregados nos perfis. Identificador formalmente válido não comprova situação cadastral nem vínculo com endereço. O relatório omite amostras integrais desses campos.

| Semestre | Linhas iguais: grupos / registros / excedentes | Chave candidata: grupos / registros / excedentes | Chave inelegível | Grupos com divergência de preço | Registros nesses grupos | Tamanho dos grupos conflitantes |
|---|---|---|---|---|---|---|
| 2025.1 | 1 / 9.114 / 9.113 | 0 / 0 / 0 | 9.114 | 0 | 0 | — |
| 2025.2 | 0 / 0 / 0 | 0 / 0 / 0 | 0 | 0 | 0 | — |
| 2026.1 | 0 / 0 / 0 | 0 / 0 / 0 | 0 | 0 | 0 | — |

A chave candidata junta CNPJ numérico (sem pontuação, mantendo zeros), produto, data e unidade. A elegibilidade usa formato de CNPJ, data válida e produto e unidade preenchidos. A validação de dígito verificador é diagnóstico separado. Conflitos distinguem valores numéricos e estados ausente/inválido para venda e compra. SHA-256 das tuplas em memória permite comparar igualdade por representação e suprime qualquer divulgação de identificadores.

Entre semestres, foram observados 0 grupos de linhas repetidas e 0 grupos de chaves repetidas. Dentro dos semestres, houve 9.113 excedentes de linha inteira no bloco vazio. As 1.227.029 chaves elegíveis foram únicas e não houve conflitos de preço entre chaves iguais. A granularidade candidata é observação de preço por estabelecimento, produto, data e unidade. A validade da combinação como chave primária depende da metodologia de coleta e de outros recortes.

## Perfil de preços

| Semestre | Produto | Unidade | N numérico | Aus. / invál. | Zeros / neg. | Mín. / máx. | Média | DP pop. | P1 / Q1 / med. / Q3 / P95 / P99 | IQR abaixo / acima |
|---|---|---|---|---|---|---|---|---|---|---|
| 2025.1 |  |  | 0 | 9.114 / 0 | — / — | — / — | — | — | — / — / — / — / — / — | — / — |
| 2025.1 | DIESEL | R$ / litro | 45.771 | 0 / 0 | 0 / 0 | 5,29 / 8,33 | 6,239 | 0,400 | 5,49 / 5,97 / 6,19 / 6,45 / 6,92 / 7,50 | 0 / 1.079 |
| 2025.1 | DIESEL S10 | R$ / litro | 76.134 | 0 / 0 | 0 / 0 | 5,19 / 8,99 | 6,292 | 0,413 | 5,49 / 5,99 / 6,29 / 6,49 / 6,99 / 7,61 | 5 / 1.439 |
| 2025.1 | ETANOL | R$ / litro | 92.598 | 0 / 0 | 0 / 0 | 3,19 / 6,89 | 4,478 | 0,459 | 3,59 / 4,14 / 4,47 / 4,79 / 5,25 / 5,61 | 0 / 725 |
| 2025.1 | GASOLINA | R$ / litro | 110.818 | 0 / 0 | 0 / 0 | 4,99 / 8,99 | 6,288 | 0,405 | 5,49 / 5,99 / 6,28 / 6,49 / 6,98 / 7,49 | 114 / 1.986 |
| 2025.1 | GASOLINA ADITIVADA | R$ / litro | 85.580 | 0 / 0 | 0 / 0 | 5,19 / 9,49 | 6,483 | 0,410 | 5,69 / 6,21 / 6,49 / 6,69 / 7,09 / 7,73 | 43 / 1.423 |
| 2025.1 | GNV | R$ / m³ | 9.508 | 0 / 0 | 0 / 0 | 3,79 / 6,49 | 4,808 | 0,435 | 3,99 / 4,49 / 4,74 / 4,99 / 5,49 / 6,39 | 0 / 326 |
| 2025.2 | DIESEL | R$ / litro | 40.198 | 0 / 0 | 0 / 0 | 5,24 / 8,39 | 6,058 | 0,381 | 5,49 / 5,79 / 5,99 / 6,25 / 6,79 / 7,35 | 0 / 1.098 |
| 2025.2 | DIESEL S10 | R$ / litro | 68.407 | 0 / 0 | 0 / 0 | 4,73 / 9,29 | 6,111 | 0,395 | 5,49 / 5,89 / 5,99 / 6,29 / 6,79 / 7,39 | 5 / 2.222 |
| 2025.2 | ETANOL | R$ / litro | 85.155 | 0 / 0 | 0 / 0 | 3,09 / 7,44 | 4,436 | 0,462 | 3,59 / 4,09 / 4,39 / 4,75 / 5,27 / 5,60 | 3 / 646 |
| 2025.2 | GASOLINA | R$ / litro | 101.605 | 0 / 0 | 0 / 0 | 4,99 / 9,29 | 6,199 | 0,401 | 5,48 / 5,95 / 6,19 / 6,39 / 6,80 / 7,39 | 181 / 1.498 |
| 2025.2 | GASOLINA ADITIVADA | R$ / litro | 80.111 | 0 / 0 | 0 / 0 | 5,19 / 9,59 | 6,406 | 0,421 | 5,64 / 6,15 / 6,39 / 6,59 / 6,99 / 7,59 | 93 / 1.463 |
| 2025.2 | GNV | R$ / m3 | 8.732 | 0 / 0 | 0 / 0 | 3,39 / 6,49 | 4,665 | 0,442 | 3,99 / 4,38 / 4,59 / 4,99 / 5,39 / 5,99 | 5 / 190 |
| 2026.1 | DIESEL | R$ / litro | 45.814 | 0 / 0 | 0 / 0 | 5,09 / 9,45 | 6,760 | 0,667 | 5,59 / 6,19 / 6,79 / 7,25 / 7,89 / 8,34 | 0 / 77 |
| 2026.1 | DIESEL S10 | R$ / litro | 77.116 | 0 / 0 | 0 / 0 | 5,33 / 9,99 | 6,887 | 0,690 | 5,67 / 6,29 / 6,98 / 7,39 / 7,99 / 8,45 | 0 / 134 |
| 2026.1 | ETANOL | R$ / litro | 93.891 | 0 / 0 | 0 / 0 | 2,89 / 6,99 | 4,710 | 0,538 | 3,49 / 4,39 / 4,69 / 4,99 / 5,59 / 5,99 | 874 / 1.464 |
| 2026.1 | GASOLINA | R$ / litro | 110.923 | 0 / 0 | 0 / 0 | 5,09 / 9,79 | 6,563 | 0,429 | 5,69 / 6,29 / 6,54 / 6,79 / 7,29 / 7,74 | 216 / 2.596 |
| 2026.1 | GASOLINA ADITIVADA | R$ / litro | 86.231 | 0 / 0 | 0 / 0 | 5,36 / 9,89 | 6,760 | 0,436 | 5,89 / 6,49 / 6,75 / 6,99 / 7,49 / 7,96 | 278 / 1.705 |
| 2026.1 | GNV | R$ / m³ | 8.437 | 0 / 0 | 0 / 0 | 3,28 / 6,49 | 4,538 | 0,497 | 3,57 / 4,19 / 4,49 / 4,85 / 5,45 / 5,99 | 0 / 251 |

O JSON inclui ambos os campos de preço, com registros ausentes ou inválidos contabilizados por produto e unidade, e percentis e dispersão quando há valores numéricos. `Valor de Compra` tem 0 valores numéricos no recorte. A documentação da ANP situa o encerramento da observação de compra antes do período do projeto. Os grupos de venda apresentaram suas faixas e sinais de dispersão no quadro acima. Valores por litro e metro cúbico não foram agregados. [Inventário de qualidade](DATA_QUALITY_INVENTORY.md) · [Perfil de preços](../../reports/discovery/anp_profile.json)

## IBGE · Cadastro observado em 04/12/2026

O array tem 5.571 registros e 5.571 códigos distintos. Tipos do código municipal: int 5.571. O nome tem cardinalidade 5.298. São 0 grupos de código repetido, 232 grupos de nome exato repetido (505 registros) e 0 grupos de nome e UF repetidos. O teste exploratório de caixa, acento e espaços por UF identificou 0 grupos ambíguos.

| Grande região | Municípios observados |
|---|---|
| Centro-Oeste | 468 |
| Nordeste | 1.794 |
| Norte | 450 |
| Sudeste | 1.668 |
| Sul | 1.191 |

Por UF: AC 22, AL 102, AM 62, AP 16, BA 417, CE 184, DF 1, ES 78, GO 246, MA 217, MG 853, MS 79, MT 142, PA 144, PB 223, PE 185, PI 224, PR 399, RJ 92, RN 167, RO 52, RR 15, RS 497, SC 295, SE 75, SP 645, TO 139. Ceará contém 184 registros e Fortaleza tem código 2304400. Boa Esperança do Norte (5101837) tem `microrregiao` nula. O ramo `regiao-imediata.regiao-intermediaria.UF` fornece UF MT e região Centro-Oeste. São 5.570 registros com ambos os caminhos e 0 divergências estruturais entre objetos UF quando ambos estão disponíveis. Os tipos, nulos e chaves ausentes constam por caminho JSON. A compatibilidade histórica do cadastro não foi inferida a partir da data do snapshot. [Perfil IBGE](../../reports/discovery/ibge_profile.json)

## BCB · Variação mensal do IPCA

Há 18 competências de 2025-01 a 2026-06, com datas em dd/mm/aaaa no dia 01 e taxas em texto decimal com ponto. A resposta é crescente e tem 0 meses ausentes, 0 duplicados, 0 taxas ausentes e 0 inválidas.

| Mín. | Q1 | Mediana | Q3 | Máx. | Média | DP pop. | Negativas |
|---|---|---|---|---|---|---|---|
| -0,110 | 0,195 | 0,330 | 0,575 | 1,310 | 0,417 | 0,323 | 1 |

Preços reais e mês-base ficam para etapa posterior. As estatísticas acima estão em % ao mês, exceto a coluna de contagem. [Perfil BCB](../../reports/discovery/bcb_profile.json)

## Viabilidade local e desempenho

| Fonte/semestre | Tempo (s) | Registros por segundo | Pico tracemalloc acima da linha de base (MiB) |
|---|---|---|---|
| 2025.1 | 95,49 | 4.498 | 306,88 |
| 2025.2 | 84,02 | 4.573 | 297,36 |
| 2026.1 | 84,16 | 5.019 | 264,40 |
| IBGE | 2,393 | 2.328 | 15,65 |
| BCB | 0,018 | 981 | 0,02 |

A ANP consumiu 263,67 s no total. O tempo global medido foi 267,86 s (verificação de hashes, perfis e gravação dos três perfis por fonte, até a preparação do resumo), 4.636 registros/s. Pico rastreado pelo Python de 545,41 MiB. O pico de working set do processo Windows foi 1.303,67 MiB. Working set representa memória residente e inclui custos além dos objetos Python, como a instrumentação. As quatro saídas JSON ocupam 7.404.463 bytes (7,06 MiB). O diagnóstico adicional de ordenação foi executado separadamente. Foram extraídos zero CSVs para disco.

A leitura por streaming dos ZIPs foi viável. A deduplicação exata e as cardinalidades retêm tabelas de agregação em memória, portanto a técnica pode crescer com o número de chaves. A materialização em Pandas ou PyArrow poderia aumentar o uso de memória conforme os tipos e o método de leitura. Essa configuração não foi medida. Para volume maior, medir leitura em lotes e considerar estado externo para a auditoria de duplicatas. O perfilador não introduziu custo de serviços, com espaço adicional limitado às saídas e scripts.

## Qualidade, limitações e F02.4

O inventário detalha ausências, formatos, repetições, divergências de preço e outros sinais com severidade preliminar, denominadores e decisões necessárias. Os limites IQR, equivalências ortográficas, chaves e elegibilidade ainda são critérios exploratórios. A licença específica das fontes e o acesso automatizado aos ZIPs da ANP permanecem pendentes de fases anteriores. [Inventário de qualidade](DATA_QUALITY_INVENTORY.md)

Para a F02.4, após autorização, medir a correspondência ANP–IBGE por nome e UF e documentar ambiguidades e vigência. Usar os dois ramos do IBGE na avaliação e conferir a granularidade da coleta antes de especificar chaves. Separar o bloco totalmente vazio da medição da taxa de correspondência, registrando o denominador escolhido. Avaliar a junção por competência com o IPCA e a equivalência das unidades de GNV preservando os rótulos de origem no diagnóstico.

## Reprodução e arquivos

A partir da raiz do projeto, com Python 3.13.2 disponível:

```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe" -B -E scripts/discovery/profile_snapshots.py
& "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe" -B -E scripts/discovery/check_anp_layout.py
```

A invocação por caminho absoluto foi usada nesta execução. Em outra instalação, invoque seu Python com os mesmos argumentos. O script usa caminhos relativos ao manifesto e aceita `--root`, `--manifest` e `--output`. Em caso de hash divergente, registra falha e pula o snapshot afetado. A execução emite JSONs agregados e não grava dados na árvore de originais.

Foram criados os scripts `scripts/discovery/profile_snapshots.py`, `scripts/discovery/anp_profile.py` e `scripts/discovery/check_anp_layout.py`, este relatório, o dicionário, o inventário e quatro JSONs em `reports/discovery/`. Foram atualizados `README.md`, `docs/PROJECT_STATUS.md`, `docs/ROADMAP.md` e `docs/discovery/SOURCE_CATALOG.md`. Executaram-se ainda `Get-FileHash -Algorithm SHA256`, a releitura dos documentos e verificações independentes de agregados e links. Checklist e matriz mantêm seus estados PENDING.

## Critérios de aceitação

| ID | Critério | Resultado | Evidência |
|---|---|---|---|
| AC01 | Aprovação da F02.2 | PASS | Status com autorização do proprietário em 04/12/2026. |
| AC02 | Cinco hashes conferidos | PASS | Manifesto comparado aos cinco arquivos antes do processamento. |
| AC03 | Características físicas | PASS | Membros, tamanhos, método de compressão e finais de linha. |
| AC04 | Codificação e delimitadores | PASS | Decodificação estrita e detecção de dialeto documentadas. |
| AC05 | Registros por semestre | PASS | Contagem pelo csv.reader com conferência estrutural. |
| AC06 | Mínimo acadêmico exploratório | PASS | 1.227.029 registros não vazios e 1.236.143 estruturalmente válidos. |
| AC07 | Schemas | PASS | Nomes, ordem e tipos candidatos no perfil e no dicionário. |
| AC08 | Compatibilidade | PASS | Cabeçalhos, tipos observados, representações e preenchimento comparados. |
| AC09 | Diferença de tamanho de 2025.2 | PASS | Recompressão controlada, tamanhos e contagens comparados. |
| AC10 | Ausências | PASS | Vazios, espaços, marcadores potenciais e denominadores registrados. |
| AC11 | Duplicidades | PASS | Linhas, chaves candidatas, conflitos e repetições entre semestres. |
| AC12 | Temporalidade | PASS | Datas válidas, dias observados, competências e limites por semestre. |
| AC13 | Preços | PASS | Estatísticas e IQR por semestre, campo, produto e unidade. |
| AC14 | Domínios | PASS | Cardinalidades, frequências e variações textuais. |
| AC15 | Identificadores | PASS | CEP, CNPJ e padrões de endereço sem exposição dos valores brutos. |
| AC16 | IBGE | PASS | Códigos, nomes, tipos, presença por UF e hierarquia. |
| AC17 | Caminho alternativo | PASS | Ramo alternativo identificado e comparado. |
| AC18 | BCB | PASS | 18 competências, campos, ordenação e taxas perfiladas. |
| AC19 | Dicionário | PASS | Campos ANP e caminhos IBGE e BCB documentados. |
| AC20 | Qualidade | PASS | Inventário com severidade, hipótese e decisão necessária. |
| AC21 | Desempenho | PASS | Tempos, memória Python, working set e espaço de saída. |
| AC22 | Resultados estruturados | PASS | Quatro JSONs com agregados e verificações. |
| AC23 | Scripts reproduzíveis | PASS | Comando, parâmetros, dependências e políticas de falha registrados. |
| AC24 | Originais preservados | PASS | Hashes coincidentes antes e depois da leitura. |
| AC25 | Transformação definitiva | PASS | Somente inspeção, métricas e hipóteses. |
| AC26 | Limite da fase | PASS | F02.4 permanece PENDING. |

**Total: 26 PASS, 0 FAIL e 0 NOT VERIFIED.** O parecer técnico é de prontidão para revisão. A aprovação da F02.3 pertence ao proprietário.
