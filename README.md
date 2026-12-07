# Fuel Price Intelligence Pipeline

**Português** · [English](README.en.md)

O FPIP é um pipeline de Engenharia de Dados de ponta a ponta, desenvolvido para a disciplina de Linguagens de Programação. Extrai, integra e publica preços observados de revenda para comparar combustíveis, meses e territórios. Vincula observações da ANP à geografia do IBGE e ao IPCA mensal, com contratos, linhagem e versões de publicação auditáveis.

## Resultados nacionais · janeiro de 2025 a junho de 2026

Cobertura nacional da amostra pesquisada. Os tempos e a memória correspondem a duas execuções locais.

| Indicador | Resultado e universo |
| --- | --- |
| Extração | 1.241.732 registros extraídos: 1.236.143 observações ANP, 5.571 registros IBGE e 18 competências BCB/SGS. |
| Integração | 1.227.029 observações integradas e 9.114 rejeições por ausência de conteúdo, do total de 1.236.143 registros ANP. |
| Produtos | DP-01: 1.227.029 linhas. DP-02: 86.304. DP-03: 319.450. DP-04: 14.458. DP-05: 56.442 métricas, com eventos separados. |
| Qualidade | 22.139 sinais IQR de preço de venda no universo ANP integrado. São alertas preservados no histórico. |
| Etanol/gasolina | 594.990 observações candidatas: 536.196 em 268.098 pares completos posto–dia e 58.794 sem contraparte. |
| Desempenho local | 267,105 s e 263,640 s, com picos de memória residente de 3,10 e 3,14 GiB, em Windows, Python 3.13.2 e i7-13620H. |
| CI | Windows: 198 testes de projeto e 43 acadêmicos. Ubuntu 24.04: 197 de projeto e 43 acadêmicos, com um teste exclusivo de Windows ignorado. Cobertura combinada de 92,38% em ambos. |

[Carga e desempenho](docs/implementation/F06_5_LOAD_END_TO_END_REPORT.md) · [CI](https://github.com/jopsico/fuel-price-intelligence-pipeline/actions/runs/47916572563)

## Arquitetura

```mermaid
flowchart LR
    subgraph Sources["Fontes oficiais"]
        S["ANP · IBGE · BCB"] --> F["Observações, território e IPCA"]
    end
    subgraph Pipeline["ETL Python"]
        E["Extração e integridade"] --> T["Transformação e linhagem"] --> L["Carga e validação"]
    end
    subgraph DVC["Reprodução DVC"]
        D["Ponteiros e cache privado"] --> G["dvc repro"]
    end
    subgraph Outputs["Cinco produtos versionados"]
        P["manifest.json / current.json"]
        P --> A1["DP-01 · Histórico"]
        P --> A2["DP-02 · Territórios"]
        P --> A3["DP-03 · Bandeiras"]
        P --> A4["DP-04 · Etanol e gasolina"]
        P --> A5["DP-05 · Qualidade"]
    end
    F --> E
    G -.-> E
    L --> P
```

O pacote Python 3.13.2 usa PyArrow para Parquet, CSV e JSON para interoperabilidade e `Decimal` para os cálculos monetários. A extração valida a revisão dos snapshots e sua integridade. A transformação normaliza e junta as fontes, separa rejeições de alertas e calcula indicadores. A carga valida contratos e hashes antes de promover o ponteiro da versão. O DVC versiona os insumos e chama o mesmo ETL offline. A CI verifica o wheel e as fixtures no Windows e no Ubuntu 24.04.

## Fontes e atribuição

- **ANP** — Série Histórica de Preços de Combustíveis, observações de revenda em ZIPs semestrais. [Série oficial](https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/serie-historica-de-precos-de-combustiveis)
- **IBGE** — API de Localidades, códigos de municípios, UFs e regiões. [Documentação oficial](https://servicodados.ibge.gov.br/api/docs/localidades)
- **IBGE / Banco Central do Brasil** — IPCA mensal produzido pelo IBGE e disponibilizado pelo BCB no SGS 433. [Ficha oficial](https://www3.bcb.gov.br/sgspub/consultarmetadados/consultarMetadadosSeries.do?method=consultarMetadadosSeriesInternet&hdOidSerieSelecionada=433)

## Produtos e interpretação

| Produto | Saída | Finalidade |
| --- | --- | --- |
| DP-01 | `prices/*.parquet` | Histórico integrado por observação, com linhagem e diagnósticos. |
| DP-02 | `territorial.csv` | Indicadores mensais territoriais por produto, unidade e ponderação. |
| DP-03 | `brands.csv` | Indicadores por bandeira literal e recorte territorial. |
| DP-04 | `ethanol_gasoline.csv` | Média das razões por posto–dia e razão das médias por município–mês. |
| DP-05 | `quality.json` | Métricas de qualidade e registros operacionais separados. |

As comparações usam a amostra observada. As médias por observação e equiponderadas por município usam denominadores distintos. O IPCA nacional compõe os fatores mensais até a base de junho de 2026. Sinais IQR são diagnósticos e permanecem no histórico. O cadastro territorial é o snapshot disponível na aquisição, com vigência histórica não confirmada. A ausência de preço de compra impede estimar margens. As razões etanol/gasolina comparam preços e não medem eficiência veicular. As evidências técnicas registram validação dos cinco produtos, equivalência lógica entre execuções e cobertura acima do limiar de 90%.

## Instalação e reprodução

Use **Python 3.13.2** em ambiente virtual separado. O Windows aplica as restrições transitivas verificadas. No Linux, o pacote declara as versões diretas. Execute a partir da raiz do clone.

```text
git clone https://github.com/jopsico/fuel-price-intelligence-pipeline.git
cd fuel-price-intelligence-pipeline
```

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -c requirements-windows-py313.txt -e . pytest==9.2.0
```

```bash
python3.13 --version
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -e . pytest==9.2.0
```

```text
python -m pip check
python -m fpip --version
python -m fpip run --help
python -m pytest tests/test_load.py::test_real_cli_composition_reloads_products_and_repeats_on_fixtures -q
python -m pytest -q -s docs/quality/ta048_recovery_probe.py
```

O segundo teste documenta a recuperação em uma área temporária. Ele cria uma versão válida, adultera um snapshot sintético, confere a divergência de SHA-256 e o erro de integridade na extração e a preservação do ponteiro e dos produtos anteriores, restaura a entrada e executa novamente a CLI. O novo manifesto identifica a versão anterior e os cinco produtos.

O teste direcionado cria três fontes sintéticas, percorre a CLI e verifica os cinco produtos, a integridade e a repetição. É o caminho de reprodução para quem não tem acesso aos snapshots.

### Dados reais com acesso autorizado

Use os três ZIPs semestrais da ANP, a resposta nacional da API de Localidades do IBGE e a resposta SGS 433 de janeiro/2025 a junho/2026. Confira a proveniência, os nomes relativos, os tamanhos e os SHA-256 no [manifesto](reports/discovery/acquisition_manifest.json). Disponha as cópias autorizadas nos caminhos do manifesto sob `data/raw/`. Se um download oficial entregar bytes diferentes, trate-o como outra revisão. A revisão histórica verificada usou ZIPs ANP adquiridos manualmente diante do bloqueio HTTP observado.

```text
python -m fpip run --root . --mode local --input data/raw --manifest reports/discovery/acquisition_manifest.json --output data/processed --log-dir reports/execution --start-month 2025-01 --end-month 2026-06
```

Abra `data/processed/current.json` para encontrar o manifesto e os produtos em `data/processed/versions/`. Os eventos ficam em `reports/execution/`. Em caso de falha, consulte o diagnóstico e confira a revisão dos insumos antes de repetir. A versão publicada anterior continua disponível enquanto a nova tentativa não é promovida.

### Aquisição oficial sem DVC

Use o modo HTTP para obter os cinco insumos e executar o ETL em uma única chamada. O manifesto contém os três endereços HTTPS da ANP, a chamada nacional de municípios do IBGE e a consulta BCB/SGS 433 para janeiro/2025 a junho/2026. A CLI verifica os bytes e o SHA-256 e guarda as revisões em data/raw/revisions. Nenhuma credencial de dados ou configuração DVC é necessária.

```text
python -c "from pathlib import Path; Path('data/raw').mkdir(parents=True, exist_ok=True)"
python -m fpip run --root . --mode http --input data/raw --manifest reports/discovery/acquisition_manifest.json --output data/processed --log-dir reports/execution --start-month 2025-01 --end-month 2026-06
python -c "import json; from pathlib import Path; p=Path('data/processed'); print((p/json.loads((p/'current.json').read_text(encoding='utf-8'))['manifest']).read_text(encoding='utf-8'))"
python -c "from pathlib import Path; import pyarrow.parquet as pq; f=next(Path('data/processed').glob('versions/*/prices/*.parquet')); print(pq.ParquetFile(f).metadata.num_rows)"
```

A aquisição atual só reproduz a revisão histórica se todos os hashes coincidirem. Se houver HTTP 403, consulte os links oficiais em um navegador normal e use o modo local com os arquivos verificados. Se os bytes divergirem, preserve os originais e registre outra revisão separadamente. Os snapshots históricos autorizados são uma alternativa offline, sujeitos às permissões e à autorização de compartilhamento.

Para inspecionar a execução, abra data/processed/current.json e o manifesto da versão. Abra os três CSVs em um leitor tabular, quality.json como JSON e os Parquets com PyArrow. Os logs JSONL ficam em reports/execution. Para evidências marcadas privadas nos relatórios, use os manifestos, testes e instruções que acompanham este repositório. Os arquivos privados e seus links não são necessários para executar a rota HTTP.

### DVC

Em clone separado, com a venv ativa e acesso ao armazenamento privado, substitua os dois caminhos de exemplo abaixo. Confira os SHA-256 restaurados antes de executar o estágio. As saídas ficam em `data/reproduction/published/` e os eventos em `data/reproduction/events/`. O comparador verifica a equivalência lógica, considerando os campos operacionais variáveis.

```text
python -m pip install dvc==3.67.1
dvc remote add --local -d fpip-local "<private-store>"
dvc pull data/raw/anp/ca-2025-01.zip.dvc data/raw/anp/ca-2025-02.zip.dvc data/raw/anp/ca-2026-01.zip.dvc data/raw/ibge/municipalities.json.dvc data/raw/bcb/ipca_2025-01_2026-06.json.dvc
dvc repro --force --no-run-cache reproduce
python scripts/verify_reproduction.py "<reference-publication>" data/reproduction/published
```

## Testes e CI

Para executar a suíte acadêmica, instale os extras de desenvolvimento e acadêmicos.

```text
python -m pip install ".[dev,academic]"
```

No Windows, acrescente -c requirements-windows-py313.txt à instalação.

```text
python -m ruff check src tests examples/academic scripts/verify_reproduction.py
python -m ruff format --check src tests examples/academic scripts/verify_reproduction.py
python -m pytest --cov=fpip --cov-branch --cov-report=term-missing --cov-fail-under=90
python -m pytest examples/academic
```

A CI constrói e instala o wheel, verifica a CLI, roda as suítes sintéticas e aplica o limiar combinado de linhas e ramificações. O teste de compartilhamento de arquivo específico do Windows é ignorado no Linux.

## Estrutura do repositório

| Caminho | Conteúdo |
| --- | --- |
| `src/fpip/` | ETL Python |
| `tests/`, `examples/academic/` | Testes sintéticos e exemplos acadêmicos |
| `docs/` | Desenho, contratos e rastreabilidade |
| `data/raw/`, `dvc.yaml`, `dvc.lock` | Ponteiros e grafo de reprodução |
| `reports/discovery/acquisition_manifest.json` | Proveniência e hashes dos snapshots |
| `.github/workflows/ci.yml` | CI Windows e Linux |

## Direitos e referências

A licença MIT cobre somente o código próprio do FPIP. Dependências conservam suas licenças. Arquivos de dados reais, brutos ou derivados, e materiais acadêmicos de terceiros permanecem privados. Os resumos estatísticos nacionais apresentados foram autorizados para preparação, sujeitos à liberação final. Consulte os termos de cada fonte para obtenção, atribuição e reuso.

[Arquitetura](docs/architecture/SYSTEM_ARCHITECTURE.md) · [Contratos físicos](docs/architecture/PHYSICAL_DATA_CONTRACTS.md) · [Catálogo de produtos](docs/requirements/DATA_PRODUCTS_CATALOG.md) · [Fontes](docs/discovery/SOURCE_CATALOG.md) · [CI](.github/workflows/ci.yml) · [Licença](LICENSE)
