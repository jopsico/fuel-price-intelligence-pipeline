# Fuel Price Intelligence Pipeline

[Português](README.md) · **English**

The Fuel Price Intelligence Pipeline (FPIP) was developed for a Programming Languages course. Its aim is to analyze fuel prices in Brazil from January 2025 through June 2026, with a focus on Ceará and the Northeast.

The project uses a Python pipeline to bring together data from several sources so that fuel prices can be compared across regions and periods while accounting for inflation and the quality of the input data.

## Data sources

- **ANP**. Historical retail fuel prices in three semiannual archives. [ANP](https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/serie-historica-de-precos-de-combustiveis)
- **IBGE**. Information on Brazilian municipalities, states, and regions from the Localities API. [IBGE](https://servicodados.ibge.gov.br/api/docs/localidades)
- **Central Bank of Brazil**. The historical IPCA series, produced by IBGE, made available as SGS series 433, and used to adjust prices for inflation. [Central Bank of Brazil](https://www3.bcb.gov.br/sgspub/consultarmetadados/consultarMetadadosSeries.do?method=consultarMetadadosSeriesInternet&hdOidSerieSelecionada=433)

The [acquisition manifest](reports/discovery/acquisition_manifest.json) records the URLs, sizes, and SHA-256 hashes for the five inputs covering January 2025 through June 2026.

## Technology

| Technology | Application |
| --- | --- |
| Python | ETL pipeline development |
| PyArrow | Parquet processing and storage |
| Requests | HTTP access to data sources |
| DVC | Data versioning and reproduction |
| Pytest | Automated testing |
| Ruff | Code formatting and quality checks |
| GitHub Actions | Continuous integration |
| Pre-commit | Checks before committing |

## Architecture

```mermaid
flowchart LR
    S["Official sources"] --> E["Extraction and SHA-256"] --> T["Transformation and indicators"] --> L["Loading and validation"] --> P["Five products, manifest, and pointer"]
    D["Local DVC"] -.-> E
```

The package uses Python 3.13.2, PyArrow for Parquet, and decimal arithmetic for monetary calculations. During extraction, the strategy selected by the [CLI](src/fpip/cli.py) reads local files or obtains them over HTTPS. The [pipeline](src/fpip/pipeline.py) passes each task's output to the next task. During loading, the [publisher](src/fpip/load/publish.py) advances the version pointer after all products and the manifest are complete. DVC calls the same CLI in a separate reproduction directory.

## Project structure

```text
.
├── src/fpip/    # Python pipeline source
├── tests/       # Project tests
├── examples/    # Academic demonstrations
├── scripts/     # Verification and recovery
├── data/        # DVC data pointers
├── reports/     # Acquisition manifest
└── .github/     # Continuous integration workflow
```

## Installation

Use Python 3.13.2 and work from the root of the clone. The Windows commands apply the platform constraints file.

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

## Run with official data

This is the main path for evaluation. HTTP mode reads the three ANP ZIPs, the IBGE Localities API, and the Central Bank's SGS series 433. The pipeline checks sizes and SHA-256 hashes against the [manifest](reports/discovery/acquisition_manifest.json). In the verified run, all five endpoints returned the historical revision without data credentials or DVC configuration.

```text
python -c "from pathlib import Path; Path('data/raw').mkdir(parents=True, exist_ok=True)"
python -m fpip run --root . --mode http --input data/raw --manifest reports/discovery/acquisition_manifest.json --output data/processed --log-dir reports/execution --start-month 2025-01 --end-month 2026-06
python -c "import json; from pathlib import Path; p=Path('data/processed'); print((p/json.loads((p/'current.json').read_text(encoding='utf-8'))['manifest']).read_text(encoding='utf-8'))"
python -c "from pathlib import Path; import pyarrow.parquet as pq; f=next(Path('data/processed').glob('versions/*/prices/*.parquet')); print(pq.ParquetFile(f).metadata.num_rows)"
```

If a file differs from the manifest, check its URL and revision before retrying. For HTTP 403, check the official links in a browser. If you have authorized copies with matching hashes, place them at the manifest paths and use local mode.

```text
python -m fpip run --root . --mode local --input data/raw --manifest reports/discovery/acquisition_manifest.json --output data/processed --log-dir reports/execution --start-month 2025-01 --end-month 2026-06
```

## Products and results

The published version is under `data/processed/versions/<run_id>/`. The pointer at `data/processed/current.json` identifies the current version's manifest. JSONL logs are under `reports/execution/`.

| Product | File and interpretation | Rows or metrics |
| --- | --- | ---: |
| DP-01 · Integrated price history | `prices/*.parquet`, one row per observation | 1,227,029 |
| DP-02 · Territories | `territorial.csv`, monthly indicators by area, product, and unit | 86,304 |
| DP-03 · Brands | `brands.csv`, indicators by brand as reported in the source and area | 319,450 |
| DP-04 · Ethanol and gasoline | `ethanol_gasoline.csv`, comparison measures by month and territory | 14,458 |
| DP-05 · Quality | `quality.json`, quality metrics and a separate events section | 56,442 |

The commands above display the manifest and the row count for a Parquet partition. The three CSVs can be read in a tabular viewer and DP-05 in a JSON reader. The reference run extracted **1,241,732 records**: 1,236,143 from ANP, 5,571 from IBGE, and 18 from BCB. Of the ANP inputs, **1,227,029 observations were integrated**, and 9,114 were rejected for missing content. The 22,139 IQR flags were retained as alerts. The verified HTTP run took 283.084 s including acquisition, with peak resident memory of 3.16 GiB in the Windows test environment.

## Synthetic verification

These tests use fictitious inputs and can verify the installation without downloading the real files. The first covers all five products. The second introduces an integrity failure, checks that the prior version remains available, and performs recovery.

```text
python -m pip check
python -m fpip --version
python -m fpip run --help
python -m pytest tests/test_load.py::test_real_cli_composition_reloads_products_and_repeats_on_fixtures -q
python -m pytest -q -s scripts/ta048_recovery_probe.py
```

## Local reproduction with DVC

This path uses a separate clone and authorized access to a local store. Replace the example paths and check SHA-256 hashes before running the stage. On Windows, also apply the project constraints to the DVC installation. Stage outputs are under `data/reproduction/published/`, and events are under `data/reproduction/events/`.

```text
python -m pip install dvc==3.67.1
dvc remote add --local -d fpip-local "<private-store>"
dvc pull data/raw/anp/ca-2025-01.zip.dvc data/raw/anp/ca-2025-02.zip.dvc data/raw/anp/ca-2026-01.zip.dvc data/raw/ibge/municipalities.json.dvc data/raw/bcb/ipca_2025-01_2026-06.json.dvc
dvc repro --force --no-run-cache reproduce
python scripts/verify_reproduction.py "<reference-publication>" data/reproduction/published
```

## Tests and evidence

Install the development and academic extras to run the full suites. On Windows, add `-c requirements-windows-py313.txt` to the installation command.

```text
python -m pip install ".[dev,academic]"
```

```text
python -m ruff check src tests examples/academic scripts/verify_reproduction.py
python -m ruff format --check src tests examples/academic scripts/verify_reproduction.py
python -m pytest --cov=fpip --cov-branch --cov-report=term-missing --cov-fail-under=90
python -m pytest examples/academic
```

The [CI run for published commit `8416aff`](https://github.com/jopsico/fuel-price-intelligence-pipeline/actions/runs/47938086960) passed on Windows and Ubuntu 24.04. Local verification recorded 198 passing project tests, 43 passing academic cases, and **92.38% combined line and branch coverage**. In a clean clone, the HTTP run exited successfully, and all five products were compared with the historical revision for content and integrity.

## Course concepts in the code

The course asks for a modular, object-oriented Python pipeline that extracts at least 10,000 records, transforms the extracted data, and loads the results. FPIP implements this sequence in the [extraction](src/fpip/extract/task.py), [transformation](src/fpip/transform/task.py), and [loading](src/fpip/load/task.py) modules. The [task and context abstractions](src/fpip/core.py) define how objects collaborate. The [transport factory and strategies](src/fpip/extract/transport.py) choose the input path. The [orchestrator](src/fpip/pipeline.py) uses a decorator to observe tasks, reports failures through [domain exceptions](src/fpip/errors.py), and writes [JSONL events](src/fpip/events.py). [pyproject.toml](pyproject.toml) declares the Python package and console entry point. The [academic examples](examples/academic/README.md) complement the project tests.

## Limitations, attribution, and license

The indicators describe the surveyed sample. National IPCA adjusts prices to June 2026 and serves as a time deflator. Observation-weighted means and equally weighted municipal means use different denominators. DP-04 separates the mean of station-day price ratios from the ratio of municipality-month averages. There were 268,098 complete pairs among 594,990 candidate observations, with 58,794 unmatched. This analysis compares prices, while vehicle efficiency is outside its scope. The historical validity of the municipality registry was not confirmed, and missing purchase prices prevent margin estimates.

Each source's terms continue to apply. Official revisions may change or be temporarily unavailable. The manifest records the provenance of each input, and the repository distributes code, documentation, and reproduction metadata. Raw and derived real files and third-party academic materials remain private. Original code is licensed under MIT. [ANP terms](https://www.gov.br/anp/pt-br/acesso-a-informacao/termos-de-uso-privacidade-e-seguranca-1) · [IBGE terms](https://www.ibge.gov.br/acesso-informacao/acoes-e-programas/politica-de-privacidade.html) · [BCB terms](https://www.bcb.gov.br/acessoinformacao/politicaprivacidade) · [License](LICENSE) · [What the license covers](LICENSING.md)
