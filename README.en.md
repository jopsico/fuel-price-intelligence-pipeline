# Fuel Price Intelligence Pipeline

[Português](README.md) · **English**

FPIP is an end-to-end data engineering pipeline developed for a Programming Languages course. It extracts, integrates, and publishes observed retail fuel prices for comparisons across fuels, months, and territories. It links ANP observations to IBGE geography and monthly IPCA, with data contracts, lineage, and auditable publication versions.

## Nationwide results · January 2025 through June 2026

Nationwide coverage of the surveyed sample. Runtime and memory are from two local runs.

| Indicator | Result and population |
| --- | --- |
| Extraction | 1,241,732 extracted records: 1,236,143 ANP observations, 5,571 IBGE records, and 18 BCB/SGS monthly observations. |
| Integration | 1,227,029 integrated observations and 9,114 records rejected for missing content, out of 1,236,143 ANP records. |
| Products | DP-01: 1,227,029 rows. DP-02: 86,304. DP-03: 319,450. DP-04: 14,458. DP-05: 56,442 metrics, with events kept separately. |
| Quality | 22,139 sale-price IQR flags in the integrated ANP population. The alerts were retained in the history. |
| Ethanol/gasoline | 594,990 eligible observations: 536,196 in 268,098 complete station-day pairs and 58,794 unmatched. |
| Local performance | 267.105 s and 263.640 s, with peak resident memory of 3.10 and 3.14 GiB, on Windows, Python 3.13.2, and i7-13620H. |
| CI | Windows: 198 project tests and 43 academic cases. Ubuntu 24.04: 197 project tests and 43 academic cases, with one Windows-only test skipped. Combined coverage was 92.38% on both. |

[Loading and performance](docs/implementation/F06_5_LOAD_END_TO_END_REPORT.md) · [CI](https://github.com/jopsico/fuel-price-intelligence-pipeline/actions/runs/47916572563)

## Architecture

```mermaid
flowchart LR
    subgraph Sources["Official sources"]
        S["ANP · IBGE · BCB"] --> F["Observations, geography, and IPCA"]
    end
    subgraph Pipeline["Python ETL"]
        E["Extraction and integrity"] --> T["Transformation and lineage"] --> L["Loading and validation"]
    end
    subgraph DVC["DVC reproduction"]
        D["Pointers and private cache"] --> G["dvc repro"]
    end
    subgraph Outputs["Five versioned products"]
        P["manifest.json / current.json"]
        P --> A1["DP-01 · Price history"]
        P --> A2["DP-02 · Territories"]
        P --> A3["DP-03 · Brands"]
        P --> A4["DP-04 · Ethanol and gasoline"]
        P --> A5["DP-05 · Quality"]
    end
    F --> E
    G -.-> E
    L --> P
```

The Python 3.13.2 package uses PyArrow for Parquet, CSV and JSON for interoperability, and `Decimal` for monetary calculations. Extraction validates the snapshot revision and integrity. Transformation normalizes and joins sources, distinguishes rejections from warnings, and computes indicators. Loading validates contracts and hashes before advancing the publication pointer. DVC tracks inputs and invokes the same offline ETL. CI checks the wheel and fixtures on Windows and Ubuntu 24.04.

## Sources and attribution

- **ANP** — Historical Fuel Price Series, retail observations in semiannual ZIP archives. [Official series](https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/serie-historica-de-precos-de-combustiveis)
- **IBGE** — Localities API for Brazilian municipality codes, states, and regions. [Official documentation](https://servicodados.ibge.gov.br/api/docs/localidades)
- **IBGE / Central Bank of Brazil** — Monthly IPCA produced by IBGE and distributed by the Central Bank as SGS series 433. [Official metadata](https://www3.bcb.gov.br/sgspub/consultarmetadados/consultarMetadadosSeries.do?method=consultarMetadadosSeriesInternet&hdOidSerieSelecionada=433)

## Data products and interpretation

| Product | Output | Purpose |
| --- | --- | --- |
| DP-01 | `prices/*.parquet` | Integrated observation history with lineage and diagnostics. |
| DP-02 | `territorial.csv` | Monthly territorial indicators by product, unit, and weighting method. |
| DP-03 | `brands.csv` | Indicators by literal brand and geographic slice. |
| DP-04 | `ethanol_gasoline.csv` | Mean of station-day ratios and ratio of municipality-month means. |
| DP-05 | `quality.json` | Data quality metrics with separate operational records. |

Comparisons use the observed sample. Observation-weighted and equally weighted municipal means use different denominators. The national IPCA compounds monthly factors to the June 2026 base. IQR flags are diagnostic and remain in the history. The geographic registry reflects the snapshot collected at acquisition, with historical validity unconfirmed. Purchase prices are absent, so margins cannot be estimated. Ethanol-to-gasoline ratios compare prices and do not measure vehicle efficiency. Technical evidence shows validation of the five products, logical equivalence across runs, and coverage above the 90% threshold.

## Installation and reproduction

Use **Python 3.13.2** in a separate virtual environment. Windows uses verified transitive constraints. On Linux, direct dependencies are pinned in the package metadata. Run these commands from the clone root.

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

The second test documents recovery in a temporary workspace. It creates a valid version, corrupts a synthetic snapshot, checks the SHA-256 mismatch and the extraction integrity error and preservation of the prior pointer and products, restores the input, and runs the CLI again. The new manifest identifies the previous version and all five products.

The focused test creates three synthetic sources, exercises the CLI, and checks all five products, integrity, and repeatability. This is the reproduction path for readers who lack access to the snapshots.

### Real data with authorized access

Use the three semiannual ANP ZIPs, the nationwide IBGE Localities API response, and the SGS 433 response for January 2025 through June 2026. Check provenance, relative names, sizes, and SHA-256 hashes in the [manifest](reports/discovery/acquisition_manifest.json). Place authorized copies under `data/raw/` at the manifest paths. Treat different bytes from an official download as another revision. The verified historical run used manually acquired ANP ZIPs after the observed HTTP access issue.

```text
python -m fpip run --root . --mode local --input data/raw --manifest reports/discovery/acquisition_manifest.json --output data/processed --log-dir reports/execution --start-month 2025-01 --end-month 2026-06
```

Read `data/processed/current.json` to locate the manifest and products under `data/processed/versions/`. Events are under `reports/execution/`. If a run fails, inspect the diagnostic and verify input revisions before retrying. The prior published version remains available while the new attempt is waiting for promotion.

### Official acquisition without DVC

Use HTTP mode to obtain all five inputs and run the ETL in one call. The manifest contains the three ANP HTTPS URLs, the nationwide IBGE municipality API request, and the BCB/SGS 433 request for January 2025 through June 2026. The CLI verifies byte counts and SHA-256 and stores revisions under data/raw/revisions. No data credentials or DVC configuration are required.

```text
python -c "from pathlib import Path; Path('data/raw').mkdir(parents=True, exist_ok=True)"
python -m fpip run --root . --mode http --input data/raw --manifest reports/discovery/acquisition_manifest.json --output data/processed --log-dir reports/execution --start-month 2025-01 --end-month 2026-06
python -c "import json; from pathlib import Path; p=Path('data/processed'); print((p/json.loads((p/'current.json').read_text(encoding='utf-8'))['manifest']).read_text(encoding='utf-8'))"
python -c "from pathlib import Path; import pyarrow.parquet as pq; f=next(Path('data/processed').glob('versions/*/prices/*.parquet')); print(pq.ParquetFile(f).metadata.num_rows)"
```

Current acquisition reproduces the historical revision only when all hashes match. If HTTP 403 occurs, consult the official links in a normal browser and use local mode with verified files. If bytes differ, preserve the originals and document a separate revision. Authorized historical snapshots are an offline alternative, subject to permission and sharing approval.

To inspect the run, open data/processed/current.json and the version manifest. Use a tabular viewer for the three CSV files, a JSON reader for quality.json, and PyArrow for Parquet. JSONL logs are under reports/execution. Use the manifests, tests, and instructions included here where reports refer to private evidence. Private files and links are not required to run the HTTP route.

### DVC

In a separate clone with the virtual environment active and access to the private store, replace both example paths below. Verify restored SHA-256 hashes before running the stage. Outputs are under `data/reproduction/published/` and events under `data/reproduction/events/`. The comparator checks logical equivalence while accounting for variable operational fields.

```text
python -m pip install dvc==3.67.1
dvc remote add --local -d fpip-local "<private-store>"
dvc pull data/raw/anp/ca-2025-01.zip.dvc data/raw/anp/ca-2025-02.zip.dvc data/raw/anp/ca-2026-01.zip.dvc data/raw/ibge/municipalities.json.dvc data/raw/bcb/ipca_2025-01_2026-06.json.dvc
dvc repro --force --no-run-cache reproduce
python scripts/verify_reproduction.py "<reference-publication>" data/reproduction/published
```

## Tests and CI

Install the development and academic extras before running the academic suite.

```text
python -m pip install ".[dev,academic]"
```

On Windows, add -c requirements-windows-py313.txt to the install command.

```text
python -m ruff check src tests examples/academic scripts/verify_reproduction.py
python -m ruff format --check src tests examples/academic scripts/verify_reproduction.py
python -m pytest --cov=fpip --cov-branch --cov-report=term-missing --cov-fail-under=90
python -m pytest examples/academic
```

CI builds and installs the wheel, checks the CLI, runs the synthetic suites, and enforces the combined statement and branch coverage threshold. The Windows-specific file-sharing test is skipped on Linux.

## Repository layout

| Path | Content |
| --- | --- |
| `src/fpip/` | Python ETL |
| `tests/`, `examples/academic/` | Synthetic tests and academic examples |
| `docs/` | Design, contracts, and traceability |
| `data/raw/`, `dvc.yaml`, `dvc.lock` | Snapshot pointers and reproduction graph |
| `reports/discovery/acquisition_manifest.json` | Snapshot provenance and hashes |
| `.github/workflows/ci.yml` | Windows and Linux CI |

## Rights and references

The MIT license applies only to original FPIP code. Dependencies retain their respective licenses. Real data files, whether raw or derived, and third-party academic materials remain private. The national statistical summaries shown here were authorized for preparation, subject to final release approval. Refer to each source's terms for acquisition, attribution, and reuse.

[Architecture](docs/architecture/SYSTEM_ARCHITECTURE.md) · [Physical contracts](docs/architecture/PHYSICAL_DATA_CONTRACTS.md) · [Data products](docs/requirements/DATA_PRODUCTS_CATALOG.md) · [Sources](docs/discovery/SOURCE_CATALOG.md) · [CI](.github/workflows/ci.yml) · [License](LICENSE)
