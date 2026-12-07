# FPIP · F02.2 · Aquisição de dados

**04/12/2026 · READY FOR REVIEW.** O conjunto local contém cinco snapshots originais: três ZIPs da ANP já entregues pelo proprietário e dois JSONs adquiridos por HTTPS nesta execução. Foram verificados **36.225.939 bytes (34,548 MiB ou 0,033738 GiB)**. A conferência final das cinco cópias no disco reproduziu os tamanhos e hashes do manifesto. [Manifesto de aquisição](../../reports/discovery/acquisition_manifest.json)

## Aprovação e escopo

A aprovação condicionada da F02.1 produziu efeito em 04/12/2026 após a verificação da presença, integridade e compatibilidade dos três ZIPs locais da ANP. A decisão do proprietário autoriza o uso dos snapshots originais de aquisição manual. Os HEADs da validação original permanecem registrados como 403, e o acesso automatizado à ANP continua NOT VERIFIED. A F02.3 segue pendente de autorização. [Reconciliação da F02.1](F02_1_SOURCE_RECONCILIATION.md) · [Validação original](F02_1_SOURCE_VALIDATION_REPORT.md)

## Arquivos e integridade

| Snapshot original | Bytes | MiB | SHA-256 | Integridade |
|---|---:|---:|---|---|
| `data/raw/anp/ca-2025-01.zip` | 8.176.445 | 7,797666 | `674d69b09a1e6571e39b2fceedeed1d3b12d21e097bcec11d2d93ba7f7370a09` | PASS |
| `data/raw/anp/ca-2025-02.zip` | 17.314.933 | 16,512807 | `73faa3197a3813baa8c057b13045ea4cd799c45e51957b5094be90558f95258a` | PASS |
| `data/raw/anp/ca-2026-01.zip` | 8.263.854 | 7,881025 | `e2799f8241cb2ae9cd8e67a6116ddc990115f95c66ba08d9a573a322190562f3` | PASS |
| `data/raw/ibge/municipalities.json` | 2.470.039 | 2,355613 | `cf005d0277172793bc3c3409a926aeae307dff6a3468d75c7edf8ffb7b49cf7a` | PASS |
| `data/raw/bcb/ipca_2025-01_2026-06.json` | 668 | 0,000637 | `122eeca0b64928121f7559310cb38cf20469bd5f5444883e798f38f5a51ec014` | PASS |

### ANP

O proprietário informou que obteve os originais pelo navegador nas URLs oficiais. A data exata do download manual é desconhecida. Os arquivos foram lidos em 04/12/2026 às 17:28:28 (Fortaleza), sem alterações ou extração para disco. `zipfile.is_zipfile()` confirmou o formato e `ZipFile.testzip()` passou em todos os membros. Cada CSV tinha o nome compatível com o semestre e oito datas iniciais válidas dentro do recorte. A busca por checksum oficial, por nome de cada arquivo, não identificou valor para comparação. O SHA-256 local é uma referência de integridade da cópia, sem comprovação independente de autenticidade. [Página de origem da ANP](https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/serie-historica-de-precos-de-combustiveis)

| ZIP | CSV interno | Bytes descompactados | Bytes comprimidos do membro | CRC-32 validado |
|---|---|---:|---:|---|
| `ca-2025-01.zip` | `Preços semestrais - AUTOMOTIVOS_2025.01.csv` | 71.902.526 | 8.176.261 | `0fae530a` |
| `ca-2025-02.zip` | `Preços semestrais - AUTOMOTIVOS_2025.02.csv` | 63.739.783 | 17.314.675 | `e37a0e2d` |
| `ca-2026-01.zip` | `Preços semestrais - AUTOMOTIVOS_2026_01.csv` | 72.106.788 | 8.263.596 | `74c46434` |

### IBGE

O GET retornou **HTTP 200**, `application/json; charset=utf-8`, em 601 ms, às 17:39:07 (Fortaleza). A resposta original foi persistida como recebida. O JSON tem **5.571 registros**, todos com identificadores distintos, **27 UFs** e **5 regiões**, sem diferença na contagem da F02.1. A estrutura observada contém `id`, `nome`, `microrregiao` e `regiao-imediata`. Uma UF precisou do caminho regional alternativo e Fortaleza foi identificada pelo código 2304400. O snapshot representa a resposta de 04/12/2026. A vigência dos códigos e das fronteiras durante todo o recorte da ANP permanece por verificar. [Endpoint IBGE](https://servicodados.ibge.gov.br/api/v1/localidades/municipios)

### Banco Central

O GET do SGS 433 retornou **HTTP 200**, `application/json; charset=utf-8`, em 634 ms, às 17:39:07 (Fortaleza). A resposta original traz **18 competências** em ordem crescente, de janeiro/2025 a junho/2026, sem meses ausentes, duplicados ou fora do período. As datas são strings no formato `dd/mm/aaaa`, com dia 01, e os valores são strings decimais válidas com ponto. A série representa a taxa percentual mensal de IPCA e o snapshot foi persistido sem ajustes. [Consulta SGS 433](https://api.bcb.gov.br/dados/serie/bcdata.sgs.433/dados?formato=json&dataInicial=01%2F01%2F2025&dataFinal=30%2F06%2F2026)

## Método e proteção dos originais

- A inspeção usou PowerShell e Python 3.13.2 por caminho absoluto, com `-I -B`. `hashlib.file_digest(..., "sha256")` calculou os hashes dos ZIPs. `ZipFile.infolist()` listou tamanhos e CRC. `ZipFile.testzip()` leu os membros para verificar a integridade sem gravar os CSVs.
- Foi feito um único GET por endpoint oficial de IBGE e BCB, com `urllib.request.urlopen(..., timeout=20)`, verificação TLS padrão e limites de leitura de 10.000.000 e 65.536 bytes. Foram verificados status, tipo de mídia, codificação de transporte, completude do corpo, Content-Length quando disponível e estrutura semântica. Foi usado o corpo binário original, sem nova serialização JSON.
- O corpo validado foi gravado em temporário irmão do destino, conferido por SHA-256 e movido no Windows com renomeação sem substituição. Uma nova leitura confirmou o hash final. A execução usou código exploratório pela entrada padrão, sem scripts de produção, sem dependências externas e sem downloads adicionais da ANP.
- `Get-FileHash -Algorithm SHA256` e a leitura dos tamanhos repetiram a conferência dos cinco arquivos, dos sete notebooks e dos quatro artefatos históricos da F02.0 e F02.1. `rg --files --hidden --ignore-file .gitignore --no-ignore-parent` confirmou que os arquivos em `data/raw/` e os notebooks não aparecem na listagem filtrada. O teste com Git nativo continua programado para F05.
- A aquisição local teve custo financeiro de R$ 0. Licenças específicas e redistribuição de originais e derivados seguem com as ressalvas da F02.1. Os dados permanecem locais e o manifesto contém metadados, sem trechos de registros ou credenciais. [Investigação de termos](F02_1_SOURCE_VALIDATION_REPORT.md#licenciamento-e-atribuição)

## Arquivos criados ou atualizados

Criados os snapshots `data/raw/ibge/municipalities.json` e `data/raw/bcb/ipca_2025-01_2026-06.json`, o relatório de reconciliação da F02.1, este relatório e `reports/discovery/acquisition_manifest.json`. Atualizados `README.md`, `docs/DECISIONS.md`, `docs/PROJECT_STATUS.md`, `docs/ROADMAP.md` e `docs/discovery/SOURCE_CATALOG.md`. Os três ZIPs, os notebooks e os documentos históricos foram preservados. O `.gitignore` existente já cobre o caminho de todos os snapshots.

## Critérios de aceitação

| ID | Resultado | Evidência |
|---|---|---|
| AC01 | PASS | Três arquivos nos caminhos esperados sob `data/raw/anp/`. |
| AC02 | PASS | Assinatura, abertura ZIP e CRC dos três membros verificados. |
| AC03 | PASS | URLs e períodos registrados com proveniência manual atribuída ao proprietário e datas desconhecidas explícitas. |
| AC04 | PASS | Bytes e SHA-256 anotados e reconferidos no disco. |
| AC05 | PASS | Nomes, tamanhos, CRC e compatibilidade amostral dos três CSVs inventariados. |
| AC06 | PASS | GET do IBGE devolveu 200 e o corpo original com 5.571 registros foi validado e persistido. |
| AC07 | PASS | GET do BCB devolveu 200 e o corpo original com 18 registros foi validado e persistido. |
| AC08 | PASS | Cobertura de janeiro/2025 a junho/2026 com 18 competências únicas. |
| AC09 | PASS | Manifesto JSON válido com cinco arquivos, proveniência, tamanho e integridade. |
| AC10 | PASS | Hashes dos ZIPs preservados e hashes dos corpos HTTP coincidentes com os arquivos. |
| AC11 | PASS | Regras de exclusão e listagem real filtrada excluem todos os snapshots e materiais acadêmicos. |
| AC12 | PASS | Restrições de acesso, lacunas de licenciamento e ausência de checksum oficial documentadas. |
| AC13 | PASS | Relatório separado mantém o 403 histórico e registra o aceite condicionado. Hashes das evidências históricas conferidos. |
| AC14 | PASS | Relatório da F02.2 e matriz de aceitação concluídos. |
| AC15 | PASS | Entrega limitada à aquisição e verificações de integridade. F02.3 segue PENDING. |

**Total: 15 PASS, 0 FAIL, 0 NOT VERIFIED.** O resultado mede a aquisição autorizada. O acesso automatizado aos ZIPs da ANP, a comparação com checksum oficial e o licenciamento específico continuam NOT VERIFIED.

## Recomendação para a F02.3

Após revisão e autorização do proprietário, verificar os hashes contra o manifesto e perfilar os CSVs diretamente do ZIP, por streaming. Começar por codificação, separador, schemas e contagem por semestre para comprovar o mínimo de 10.000 linhas. Documentar cobertura temporal, nulos, duplicidades, unidades e consumo de memória antes de propor regras de tratamento. Separar a inspeção dos dados da decisão posterior sobre mapeamento histórico de municípios e correção monetária.
