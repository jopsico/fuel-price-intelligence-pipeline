# FPIP · F02.1 · Reconciliação da ANP

**04/12/2026 · APPROVED sob condição**, nos termos da autorização do proprietário. A validação local dos três ZIPs satisfez a condição para aceitar a aquisição manual e iniciar a F02.2. O relatório de validação e seu JSON preservam os resultados históricos de 19 PASS, 0 FAIL e 1 NOT VERIFIED. [Relatório de validação original](F02_1_SOURCE_VALIDATION_REPORT.md) · [Evidências originais](../../reports/discovery/source_validation.json)

| Aspecto | Resultado em 04/12/2026 |
|---|---|
| Acesso HTTP automatizado | Permanece NOT VERIFIED. Os três HEADs originais responderam HTTP 403. |
| Aquisição manual | O proprietário informou a obtenção pelo navegador nas URLs oficiais. A data exata dos downloads é desconhecida. |
| Integridade e compatibilidade | Três arquivos locais presentes com assinatura ZIP, abertura válida, CRC de todos os membros e CSV compatível na verificação amostral. |
| Autenticidade | SHA-256 local identifica cada snapshot. Nenhum checksum oficial foi localizado na página ou nas evidências oficiais da F02.1, nem nas buscas específicas por nome e checksum de 04/12/2026. A comparação com checksum oficial fica NOT VERIFIED. |
| Licenciamento e redistribuição | Mantêm-se as ressalvas da F02.1. A decisão autoriza aquisição e uso local dos snapshots nesta etapa. A licença específica dos ZIPs e o compartilhamento de originais ou derivados continuam NOT VERIFIED. |

A verificação usou Python 3.13.2 em modo isolado e acesso somente de leitura. A inspeção ocorreu em `2026-12-04T20:28:28+00:00` (17:28:28 em Fortaleza). Foram calculados os hashes dos arquivos originais, listados os membros e executado `ZipFile.testzip()` para descomprimir e verificar o CRC de cada membro sem extraí-lo para disco. A compatibilidade usou o nome do membro e até 8 KiB do início de cada CSV, com oito datas verificadas por arquivo. A cobertura temporal integral fica reservada à F02.3.

| ZIP e período pretendido | Bytes do ZIP | MiB | SHA-256 | Membro CSV e tamanho descompactado | Verificação de semestre |
|---|---:|---:|---|---|---|
| [ca-2025-01.zip](https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/arquivos/shpc/dsas/ca/ca-2025-01.zip) · 2025-01 a 2025-06 | 8176445 | 7,798 | `674d69b09a1e6571e39b2fceedeed1d3b12d21e097bcec11d2d93ba7f7370a09` | `Preços semestrais - AUTOMOTIVOS_2025.01.csv` (71902526 bytes) | 8 datas dentro do recorte, 2025-01-01 · CRC OK |
| [ca-2025-02.zip](https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/arquivos/shpc/dsas/ca/ca-2025-02.zip) · 2025-07 a 2025-12 | 17314933 | 16,513 | `73faa3197a3813baa8c057b13045ea4cd799c45e51957b5094be90558f95258a` | `Preços semestrais - AUTOMOTIVOS_2025.02.csv` (63739783 bytes) | 8 datas dentro do recorte, 2025-07-01 · CRC OK |
| [ca-2026-01.zip](https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/arquivos/shpc/dsas/ca/ca-2026-01.zip) · 2026-01 a 2026-06 | 8263854 | 7,881 | `e2799f8241cb2ae9cd8e67a6116ddc990115f95c66ba08d9a573a322190562f3` | `Preços semestrais - AUTOMOTIVOS_2026_01.csv` (72106788 bytes) | 8 datas dentro do recorte, 2026-01-02 · CRC OK |

DEC019 registra a alternativa operacional. As três cópias locais seguem em `data/raw/anp/`. [Decisões](../DECISIONS.md) · [Manifesto](../../reports/discovery/acquisition_manifest.json)
