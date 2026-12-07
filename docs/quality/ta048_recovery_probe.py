"""Verifica recuperação pela CLI com dados exclusivamente sintéticos."""

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tests"))
from test_load import check, prepare  # noqa: E402


def test_recovery(tmp_path):
    (tmp_path / "data/raw").mkdir(parents=True)
    (tmp_path / "reports/discovery").mkdir(parents=True)
    config = prepare(tmp_path)
    pointer = config.output_dir / "current.json"
    manifest = tmp_path / "reports/discovery/acquisition_manifest.json"
    entry = json.loads(manifest.read_bytes())["files"][0]
    source = tmp_path / entry["path"]
    original = source.read_bytes()

    def run():
        return subprocess.run(
            [
                sys.executable,
                "-m",
                "fpip",
                "run",
                "--root",
                str(tmp_path),
                "--mode",
                "local",
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
            check=False,
        )

    def publication():
        current = json.loads(pointer.read_bytes())
        published = config.output_dir / current["manifest"]
        assert hashlib.sha256(published.read_bytes()).hexdigest() == current["sha256"]
        result = check(published.parent)
        assert set(result["products"]) == {f"DP-{i:02}" for i in range(1, 6)}
        return result

    first = run()
    assert first.returncode == 0, first.stderr
    saved = pointer.read_bytes()
    previous = publication()

    source.write_bytes(bytes([original[0] ^ 1]) + original[1:])
    assert hashlib.sha256(source.read_bytes()).hexdigest() != entry["sha256"]
    failure = run()
    assert failure.returncode == 1, failure.stderr
    assert pointer.read_bytes() == saved
    assert publication() == previous
    events = [
        json.loads(line)
        for path in config.log_dir.glob("*.jsonl")
        for line in path.read_text(encoding="utf-8").splitlines()
    ]
    assert any(e["task"] == "extract" and e["status"] == "failed" for e in events)
    assert "extract" in failure.stderr and "IntegrityError" in failure.stderr, (
        failure.stderr
    )

    source.write_bytes(original)
    assert hashlib.sha256(source.read_bytes()).hexdigest() == entry["sha256"]
    recovered = run()
    assert recovered.returncode == 0, recovered.stderr
    final = publication()
    assert final["run_id"] != previous["run_id"]
    assert final["base_run_id"] == previous["run_id"]
    assert final["products"] == previous["products"]
    print(
        "CLI 0 -> 1 -> 0. IntegrityError at extraction, SHA-256 checked; previous pointer and products "
        "preserved; new version with all five products."
    )
