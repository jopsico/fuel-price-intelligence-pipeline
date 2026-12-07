"""Entrada para python -m fpip."""

import sys

from fpip.cli import main

if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:] or ["run"]))
