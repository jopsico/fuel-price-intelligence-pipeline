# Fuel Price Intelligence Pipeline

**Português** · [English](README.en.md)

O Fuel Price Intelligence Pipeline (FPIP) é um projeto desenvolvido para a disciplina de Linguagens de Programação, cujo objetivo é analisar os preços dos combustíveis no Brasil entre janeiro de 2025 e junho de 2026, com foco no Ceará e no Nordeste.

Para isso, foi desenvolvido um pipeline em Python que integra dados de diferentes fontes, permitindo comparar os preços dos combustíveis entre regiões e períodos, considerando também os efeitos da inflação e a qualidade dos dados obtidos.

## Fontes de dados

- **ANP**. Histórico dos preços de revenda dos combustíveis, em três arquivos semestrais. [ANP](https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/serie-historica-de-precos-de-combustiveis)
- **IBGE**. Informações sobre municípios, estados e regiões brasileiras, obtidas pela API de Localidades. [IBGE](https://servicodados.ibge.gov.br/api/docs/localidades)
- **Banco Central**. Série histórica do IPCA, produzida pelo IBGE, disponibilizada no SGS 433 e utilizada para corrigir os preços pela inflação. [Banco Central](https://www3.bcb.gov.br/sgspub/consultarmetadados/consultarMetadadosSeries.do?method=consultarMetadadosSeriesInternet&hdOidSerieSelecionada=433)

O [manifesto de aquisição](reports/discovery/acquisition_manifest.json) reúne URLs, tamanhos e SHA-256 dos cinco insumos de janeiro de 2025 a junho de 2026.

## Tecnologias utilizadas

| Tecnologia | Aplicação |
| --- | --- |
| Python | Desenvolvimento do pipeline ETL |
| PyArrow | Processamento e armazenamento em Parquet |
| Requests | Comunicação com fontes HTTP |
| DVC | Versionamento e reprodução dos dados |
| Pytest | Testes automatizados |
| Ruff | Padronização e qualidade do código |
| GitHub Actions | Integração contínua |
| Pre-commit | Verificações anteriores aos commits |

## Arquitetura

```mermaid
flowchart LR
    S["Fontes oficiais"] --> E["Extração e SHA-256"] --> T["Transformação e indicadores"] --> L["Carga e validação"] --> P["Cinco produtos, manifesto e ponteiro"]
    D["DVC local"] -.-> E
```

O pacote usa Python 3.13.2, PyArrow para Parquet e aritmética decimal nos cálculos monetários. Na extração, a estratégia escolhida pela [CLI](src/fpip/cli.py) lê arquivos locais ou consulta as fontes via HTTPS. O [pipeline](src/fpip/pipeline.py) passa os resultados de cada tarefa à seguinte. Na carga, a [publicação](src/fpip/load/publish.py) atualiza o ponteiro da versão somente quando os produtos e o manifesto estão completos. O DVC chama a mesma CLI em uma pasta separada para a reprodução.

## Estrutura do projeto

```text
.
├── src/fpip/    # Código do pipeline Python
├── tests/       # Testes do projeto
├── examples/    # Demonstrações acadêmicas
├── scripts/     # Verificação e recuperação
├── data/        # Ponteiros de dados do DVC
├── reports/     # Manifesto de aquisição
└── .github/     # Workflow de integração contínua
```

## Instalação

Use Python 3.13.2 e entre na raiz do clone. Os comandos de Windows aplicam o arquivo de restrições da plataforma.

```text
git clone https://github.com/jopsico/fuel-price-intelligence-pipeline.git
cd fuel-price-intelligence-pipeline
```

### Windows (PowerShell)

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -c requirements-windows-py313.txt -e . pytest==9.2.0
```

### Linux (Bash)

```bash
python3.13 --version
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -e . pytest==9.2.0
```

## Executar com dados oficiais

Este é o caminho principal para a avaliação. O modo HTTP consulta os três ZIPs da ANP, a API de Localidades do IBGE e a série SGS 433 do Banco Central. Os tamanhos e SHA-256 são conferidos contra o [manifesto](reports/discovery/acquisition_manifest.json). Na execução verificada, as cinco fontes retornaram a revisão histórica sem credenciais de dados ou configuração DVC.

```text
python -c "from pathlib import Path; Path('data/raw').mkdir(parents=True, exist_ok=True)"
python -m fpip run --root . --mode http --input data/raw --manifest reports/discovery/acquisition_manifest.json --output data/processed --log-dir reports/execution --start-month 2025-01 --end-month 2026-06
python -c "import json; from pathlib import Path; p=Path('data/processed'); print((p/json.loads((p/'current.json').read_text(encoding='utf-8'))['manifest']).read_text(encoding='utf-8'))"
python -c "from pathlib import Path; import pyarrow.parquet as pq; f=next(Path('data/processed').glob('versions/*/prices/*.parquet')); print(pq.ParquetFile(f).metadata.num_rows)"
```

Se um arquivo não corresponder ao manifesto, confira o endereço e a revisão antes de tentar novamente. Em caso de HTTP 403, verifique os links oficiais no navegador. Com acesso a cópias autorizadas e hashes coincidentes, coloque os arquivos nos caminhos do manifesto e use o modo local.

```text
python -m fpip run --root . --mode local --input data/raw --manifest reports/discovery/acquisition_manifest.json --output data/processed --log-dir reports/execution --start-month 2025-01 --end-month 2026-06
```

## Produtos e resultados

A versão publicada fica em `data/processed/versions/<run_id>/`. O ponteiro `data/processed/current.json` indica o manifesto que pertence à versão atual. Os logs JSONL ficam em `reports/execution/`.

| Produto | Arquivo e interpretação | Linhas ou métricas |
| --- | --- | ---: |
| DP-01 · Preços integrados | `prices/*.parquet`, histórico por observação | 1.227.029 |
| DP-02 · Territórios | `territorial.csv`, indicadores mensais por recorte, produto e unidade | 86.304 |
| DP-03 · Bandeiras | `brands.csv`, indicadores por bandeira informada na fonte e recorte | 319.450 |
| DP-04 · Etanol e gasolina | `ethanol_gasoline.csv`, medidas de comparação por mês e território | 14.458 |
| DP-05 · Qualidade | `quality.json`, métricas de qualidade e seção de eventos | 56.442 |

Os comandos anteriores exibem o manifesto e a contagem de uma partição Parquet. Também é possível abrir os três CSVs em um leitor tabular e o DP-05 em um leitor JSON. Na execução de referência, a extração leu **1.241.732 registros**: 1.236.143 da ANP, 5.571 do IBGE e 18 do BCB. Das entradas ANP, **1.227.029 foram integradas** e 9.114 rejeitadas por ausência de conteúdo. Os 22.139 sinais IQR foram preservados como alertas. A execução HTTP validada tomou 283,084 s, incluindo a aquisição, com pico de memória residente de aproximadamente 3,16 GiB no ambiente Windows do ensaio.

## Verificação sintética

Os testes abaixo usam entradas fictícias e são úteis para conferir a instalação sem baixar os arquivos reais. O primeiro percorre os cinco produtos. O segundo induz uma falha de integridade, verifica a preservação da versão anterior e executa a recuperação.

```text
python -m pip check
python -m fpip --version
python -m fpip run --help
python -m pytest tests/test_load.py::test_real_cli_composition_reloads_products_and_repeats_on_fixtures -q
python -m pytest -q -s scripts/ta048_recovery_probe.py
```

## Reprodução local com DVC

Este caminho usa um clone separado e acesso autorizado a um armazenamento local. Substitua os caminhos de exemplo e confira os SHA-256 antes de executar o estágio. No Windows, aplique também as restrições do projeto à instalação do DVC. As saídas do estágio ficam em `data/reproduction/published/`, e os eventos em `data/reproduction/events/`.

```text
python -m pip install dvc==3.67.1
dvc remote add --local -d fpip-local "<private-store>"
dvc pull data/raw/anp/ca-2025-01.zip.dvc data/raw/anp/ca-2025-02.zip.dvc data/raw/anp/ca-2026-01.zip.dvc data/raw/ibge/municipalities.json.dvc data/raw/bcb/ipca_2025-01_2026-06.json.dvc
dvc repro --force --no-run-cache reproduce
python scripts/verify_reproduction.py "<reference-publication>" data/reproduction/published
```

## Testes e evidências

Para executar as suítes completas, instale os extras de desenvolvimento e acadêmicos. No Windows, acrescente `-c requirements-windows-py313.txt` à instalação.

```text
python -m pip install ".[dev,academic]"
```

```text
python -m ruff check src tests examples/academic scripts/verify_reproduction.py
python -m ruff format --check src tests examples/academic scripts/verify_reproduction.py
python -m pytest --cov=fpip --cov-branch --cov-report=term-missing --cov-fail-under=90
python -m pytest examples/academic
```

A [CI da referência publicada `8416aff`](https://github.com/jopsico/fuel-price-intelligence-pipeline/actions/runs/47938086960) passou em Windows e Ubuntu 24.04. Na verificação local, passaram 198 testes de projeto e 43 casos acadêmicos, com **92,38% de cobertura de linhas e ramificações**. Em clone limpo, o fluxo HTTP terminou com código zero e os cinco produtos foram comparados à revisão histórica por conteúdo e integridade.

## Conceitos aplicados na disciplina

A disciplina pede um pipeline Python modular, orientado a objetos, que extraia pelo menos 10.000 registros, transforme os dados obtidos e carregue os resultados. No FPIP, os módulos de [extração](src/fpip/extract/task.py), [transformação](src/fpip/transform/task.py) e [carga](src/fpip/load/task.py) implementam esse percurso. A abstração de [tarefas e contexto](src/fpip/core.py) organiza a colaboração entre objetos. A fábrica e as estratégias de [transporte](src/fpip/extract/transport.py) selecionam a origem da leitura. O [orquestrador](src/fpip/pipeline.py) usa um decorador para observar as tarefas, registra falhas com as [exceções de domínio](src/fpip/errors.py) e emite [eventos JSONL](src/fpip/events.py). O [pyproject.toml](pyproject.toml) define o pacote e a entrada de console. Os [exemplos acadêmicos](examples/academic/README.md) complementam os testes do projeto.

## Limitações, atribuições e licença

Os indicadores descrevem a amostra pesquisada. O IPCA nacional ajusta valores para junho de 2026 e foi usado como deflator temporal. A média por observação e a média equiponderada por município têm denominadores distintos. O DP-04 separa média de razões posto–dia de razão de médias município–mês. Foram 268.098 pares completos de 594.990 observações candidatas, com 58.794 sem contraparte. Essa comparação trata de preços, e não de eficiência veicular. A vigência histórica do cadastro municipal não foi confirmada, e a ausência de preço de compra impede estimar margens.

Os termos de cada fonte continuam aplicáveis. A revisão oficial pode mudar ou ficar temporariamente indisponível. O manifesto documenta a origem de cada arquivo, e o repositório distribui código, documentação e metadados de reprodução. Arquivos reais brutos e derivados e materiais acadêmicos de terceiros permanecem privados. A licença MIT cobre o código próprio. [Termos ANP](https://www.gov.br/anp/pt-br/acesso-a-informacao/termos-de-uso-privacidade-e-seguranca-1) · [Termos IBGE](https://www.ibge.gov.br/acesso-informacao/acoes-e-programas/politica-de-privacidade.html) · [Termos BCB](https://www.bcb.gov.br/acessoinformacao/politicaprivacidade) · [Licença](LICENSE) · [O que a licença cobre](LICENSING.md)
