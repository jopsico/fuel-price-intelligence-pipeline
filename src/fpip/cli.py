"""Interface inicial do pacote."""

import argparse
import json
import sys
from collections.abc import Sequence
from pathlib import Path

from fpip import __version__
from fpip.config import load_config
from fpip.errors import ConfigError, FPIPError


def main(argv: Sequence[str] | None = None) -> int:
    """Mostra ajuda, versão ou o estado de disponibilidade do ETL."""
    parser = argparse.ArgumentParser(
        prog="fpip", description="Fuel Price Intelligence Pipeline"
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}"
    )
    commands = parser.add_subparsers(dest="command")
    run = commands.add_parser(
        "run", help="Executa extração, transformação e carga local."
    )
    extract = commands.add_parser(
        "extract", help="Extrai os snapshots locais do manifesto."
    )
    normalize = commands.add_parser(
        "normalize", help="Valida e normaliza um resultado local da extração."
    )
    normalize.add_argument("--extraction", required=True, metavar="DIRETORIO")
    integrate = commands.add_parser(
        "integrate", help="Integra dados previamente normalizados e referências locais."
    )
    integrate.add_argument("--normalization", required=True, metavar="DIRETORIO")
    integrate.add_argument("--extraction", metavar="DIRETORIO")
    analyze = commands.add_parser(
        "analyze",
        help="Gera produtos analíticos intermediários a partir da integração.",
    )
    analyze.add_argument("--integration", required=True, metavar="DIRETORIO")
    analyze.add_argument("--normalization", metavar="DIRETORIO")
    analyze.add_argument("--extraction", metavar="DIRETORIO")
    for option in (
        "config",
        "root",
        "input",
        "output",
        "manifest",
        "log-dir",
        "log-level",
        "mode",
        "start-month",
        "end-month",
    ):
        run.add_argument(f"--{option}", metavar="VALOR")
        if option not in ("start-month", "end-month"):
            extract.add_argument(f"--{option}", metavar="VALOR")
        if option not in ("input", "manifest", "mode"):
            normalize.add_argument(f"--{option}", metavar="VALOR")
        if option in ("config", "root", "output", "log-dir", "log-level"):
            integrate.add_argument(f"--{option}", metavar="VALOR")
            analyze.add_argument(f"--{option}", metavar="VALOR")
    arguments = vars(parser.parse_args(argv))
    command = arguments.pop("command")
    if command in ("run", "extract", "normalize", "integrate", "analyze"):
        extraction_directory = arguments.pop("extraction", None)
        normalization_directory = arguments.pop("normalization", None)
        integration_directory = arguments.pop("integration", None)
        try:
            config = load_config(
                arguments,
                default_output="data/interim" if command != "run" else "data/processed",
                require_sources=command in ("run", "extract"),
            )
            if command == "run":
                from fpip.load.task import run_pipeline

                outcome = run_pipeline(config)
                result = outcome.manifest
                print(
                    json.dumps(
                        {
                            "run_id": str(result.run_id),
                            "status": outcome.status.value,
                            "directory": result.directory.relative_to(
                                config.output_dir
                            ).as_posix(),
                            "products": result.counts,
                        }
                    )
                )
                return 0
            if command == "analyze":
                from fpip.transform.analytics import read_integration, run_analytics

                history = read_integration(
                    config.root / Path(integration_directory),
                    config.root / Path(normalization_directory)
                    if normalization_directory
                    else None,
                    config.root / Path(extraction_directory)
                    if extraction_directory
                    else None,
                )
                result = run_analytics(config, history)
                print(
                    json.dumps(
                        {
                            "run_id": str(result.run_id),
                            "directory": result.directory.name,
                            "products": result.counts,
                            "diagnostics": len(result.issues),
                        }
                    )
                )
                return 0
            if command == "extract":
                from fpip.extract.task import run_extraction

                result = run_extraction(config)
                print(
                    json.dumps(
                        {
                            "run_id": str(result.run_id),
                            "directory": result.directory.name,
                            "records": result.records,
                            "diagnostics": len(result.issues),
                        }
                    )
                )
                return 0
            if command == "integrate":
                from fpip.transform.integration import run_integration
                from fpip.transform.result import read_normalization

                normalized = read_normalization(
                    config.root / Path(normalization_directory),
                    config.root / Path(extraction_directory)
                    if extraction_directory
                    else None,
                )
                integrated = run_integration(config, normalized)
                print(
                    json.dumps(
                        {
                            "run_id": str(integrated.run_id),
                            "directory": integrated.directory.name,
                            "records": integrated.records,
                            "diagnostics": len(integrated.issues),
                        }
                    )
                )
                return 0
            if command == "normalize":
                from fpip.extract.result import read_extraction
                from fpip.transform.task import run_normalization

                extracted = read_extraction(config.root / Path(extraction_directory))
                result = run_normalization(config, extracted)
                print(
                    json.dumps(
                        {
                            "run_id": str(result.run_id),
                            "directory": result.directory.name,
                            "records": result.records,
                            "rejected": result.rejected,
                        }
                    )
                )
                return 0
        except ConfigError as error:
            print(f"Configuração inválida. {error}", file=sys.stderr)
            return 2
        except FPIPError as error:
            cause = error.__cause__
            detail = (
                f" ({type(cause).__name__})" if isinstance(cause, FPIPError) else ""
            )
            stage = {
                "normalize": "normalização",
                "integrate": "integração",
                "analyze": "análise",
                "run": "execução integral",
            }.get(command, "extração")
            print(f"Falha de {stage}. {error}{detail}", file=sys.stderr)
            return 1
        except KeyboardInterrupt:
            print("Etapa interrompida.", file=sys.stderr)
            return 130
    parser.print_help()
    return 0
