# Fuel Price Intelligence Pipeline (FPIP)

## English

FPIP is an individual data engineering project for comparing retail vehicle fuel prices across Brazil, with an analytical focus on Ceará and the Northeast. Its scope covers January 2025 through June 2026. The selected sources are ANP fuel-price observations, IBGE municipal geography, and monthly IPCA inflation from the Central Bank of Brazil's SGS series 433.

The planned pipeline uses Python and CSV, JSON, and Parquet, with zero financial cost. Python 3.13.2 is preferred pending dependency compatibility checks. The academic submission requires at least 10,000 extracted rows and is due on 10 December 2026.

**Project status.** The owner approved F06.6 on 7 December 2026. F06.7 is ready for review after local reproducibility checks.

## Português

O FPIP é um projeto individual de Engenharia de Dados para comparar preços de revenda de combustíveis automotivos no Brasil, com foco analítico no Ceará e no Nordeste. O recorte vai de janeiro de 2025 a junho de 2026. As fontes selecionadas são a série de preços da ANP, a API de Localidades do IBGE e o IPCA mensal da série 433 do SGS/BCB.

O pipeline planejado usa Python e os formatos CSV, JSON e Parquet, com custo de R$ 0. Python 3.13.2 é a versão preferencial, condicionada à compatibilidade das dependências. A entrega acadêmica exige pelo menos 10.000 linhas na extração e vence em 10/12/2026.

**Estado do projeto.** O proprietário aprovou a F06.6 em 07/12/2026. A F06.7 aguarda revisão após as verificações locais de reprodução.

### Bootstrap no Windows / Windows bootstrap

Crie o ambiente com Python 3.13.2. Os comandos abaixo usam o executável local diretamente. Create the environment with Python 3.13.2. The commands below call the local executable directly.

```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe" -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -c requirements-windows-py313.txt -e '.[dev,academic]'
& .\.venv\Scripts\python.exe -m pip check
& .\.venv\Scripts\python.exe -m fpip --help
& .\.venv\Scripts\fpip.exe --version
& .\.venv\Scripts\python.exe -m pytest
```

- [Bootstrap do repositório / Repository bootstrap](docs/architecture/F05_REPOSITORY_BOOTSTRAP_REPORT.md)
- [Desenho do sistema / System design](docs/architecture/F04_SYSTEM_DESIGN_REPORT.md)
- [Relatório da F03 / Requirements report](docs/requirements/F03_REQUIREMENTS_REPORT.md)
- [Especificação / Requirements specification](docs/requirements/REQUIREMENTS_SPECIFICATION.md)
- [Relatório consolidado / Discovery report](docs/discovery/F02_5_DISCOVERY_REPORT.md)
- [Integração e viabilidade / Integration and feasibility](docs/discovery/F02_4_INTEGRATION_FEASIBILITY_REPORT.md)
- [Histórico das propostas e resoluções / Business proposal resolutions](docs/discovery/PENDING_BUSINESS_DECISIONS.md)
- [Perfilamento / Data profiling](docs/discovery/F02_3_DATA_PROFILING_REPORT.md)
- [Aquisição dos dados / Data acquisition](docs/discovery/F02_2_DATA_ACQUISITION_REPORT.md)
- [Reconciliação da ANP / ANP reconciliation](docs/discovery/F02_1_SOURCE_RECONCILIATION.md)
- [Catálogo de fontes / Source catalog](docs/discovery/SOURCE_CATALOG.md)
- [Requisitos acadêmicos / Academic requirements](docs/ACADEMIC_REQUIREMENTS.md)
- [Estado do projeto / Project status](docs/PROJECT_STATUS.md)

### Execução integral local / Full local run

Com os snapshots já presentes no manifesto de aquisição, execute o ETL no ambiente existente. With the snapshots already present, run the ETL in the existing environment.

```powershell
& .\.venv\Scripts\python.exe -m fpip run
```

`fpip run` é equivalente. O ponteiro `data/processed/current.json` indica a versão local validada. Os cinco produtos e o manifesto ficam em `data/processed/versions/<run_id>/`. Os eventos ficam em `reports/execution/`. Use `fpip run --help` para consultar as opções de configuração.

### Instalação limpa no Windows / Clean installation on Windows

Em um clone privado, use o Python 3.13.2 e instale as dependências em um ambiente virtual separado. As ferramentas acadêmicas são opcionais para esta verificação.

Use Python 3.13.2 in a private clone and install the locked dependencies in a separate virtual environment. The commands build and install the wheel, check the CLI and run the synthetic project tests.

```powershell
python -m venv .venv
$p = (Resolve-Path .venv/Scripts/python.exe).Path
& $p -m pip install -c requirements-windows-py313.txt build setuptools pytest pytest-cov ruff
& $p -m build --no-isolation
$wheel = Get-ChildItem dist/fpip-*.whl | Select-Object -First 1
& $p -m pip install -c requirements-windows-py313.txt $wheel.FullName
& $p -c "import fpip; print(fpip.__file__)"
& .venv/Scripts/fpip.exe --version
& $p -m pip check
& $p -m pytest --cov=fpip --cov-branch --cov-fail-under=90
```

Com um repositório de wheels privado já preparado, acrescente `--no-index --find-links <diretório>` às duas instalações por pip. O teste usa fixtures sintéticas e dispensa os notebooks e snapshots privados.

### Restauração e reprodução com DVC

Em um clone separado com acesso ao armazenamento privado já provisionado, instale o DVC com as restrições Windows e ative a mesma venv que contém o FPIP. Substitua o caminho do exemplo pelo caminho privado autorizado.

```powershell
& .venv/Scripts/python.exe -m pip install -c requirements-windows-py313.txt dvc
. .venv/Scripts/Activate.ps1
dvc remote add --local -d fpip-local '<diretório privado fora do clone>'
dvc pull -- data/raw/anp/ca-2025-01.zip.dvc data/raw/anp/ca-2025-02.zip.dvc data/raw/anp/ca-2026-01.zip.dvc data/raw/bcb/ipca_2025-01_2026-06.json.dvc data/raw/ibge/municipalities.json.dvc
dvc repro --force --no-run-cache reproduce
```

Confira os SHA-256 restaurados com o manifesto de aquisição antes da execução. O estágio local escreve as versões e o ponteiro em `data/reproduction/published/` e os eventos em `data/reproduction/events/`. A reprodução forçada gera UUIDs e hashes de artefatos novos. Para comparar com uma referência privada, execute `python scripts/verify_reproduction.py <pasta-publicada-de-referência> data/reproduction/published`. Use `dvc pull reproduce` para restaurar os artefatos referenciados pelo lock, quando disponíveis no armazenamento privado.
