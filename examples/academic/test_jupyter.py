"""Executa células sintéticas em um processo ipykernel da mesma venv."""

import os
import subprocess
import sys
from errno import EACCES
from pathlib import Path
from queue import Empty

import pytest

CELL = """%%time
import sys
from importlib.metadata import version
from decimal import Decimal
from pathlib import Path
from fpip import __version__
from fpip.transform.normalize import parse_price

assert __version__ == version("fpip")
assert Path.cwd() not in Path(__import__("fpip").__file__).parents
assert parse_price("4,50") == (Decimal("4.50"), "VALIDO")
assert parse_price("4,50x") == (None, "VENDA_INVALIDA")
print("FPIP", __version__, parse_price("4,50")[0])
print("KERNEL", sys.executable)
"""


def test_kernel_separado(tmp_path):
    """Verifica execução real, resultado, magia e encerramento via Jupyter."""
    import zmq
    from jupyter_client import BlockingKernelClient, write_connection_file

    try:
        context = zmq.Context()
    except zmq.ZMQError as error:
        if error.errno == EACCES:
            pytest.skip("ZeroMQ sem permissão para inicializar neste sandbox")
        raise
    context.term()

    connection = tmp_path / "connection.json"
    kernel_log = tmp_path / "kernel.log"
    write_connection_file(str(connection), ip="127.0.0.1")
    client = BlockingKernelClient(connection_file=str(connection))
    client.load_connection_file()
    env = {**os.environ, "JUPYTER_RUNTIME_DIR": str(tmp_path)}
    with kernel_log.open("wb") as log:
        with subprocess.Popen(
            [sys.executable, "-m", "ipykernel_launcher", "-f", str(connection)],
            cwd=tmp_path,
            stdin=subprocess.DEVNULL,
            stdout=log,
            stderr=subprocess.STDOUT,
            env=env,
        ) as process:
            try:
                client.start_channels()
                client.wait_for_ready(timeout=15)
                streams = []
                errors = []

                def output(message):
                    if message["msg_type"] == "stream":
                        streams.append(message["content"]["text"])
                    elif message["msg_type"] == "error":
                        errors.append(message["content"])

                reply = client.execute_interactive(CELL, timeout=10, output_hook=output)
                assert reply["content"]["status"] == "ok", reply["content"]
                assert not errors
                text = "".join(streams)
                assert "FPIP " in text and "4.50" in text
                assert "CPU times" in text and "Wall time" in text
                kernel_line = next(
                    line for line in text.splitlines() if line.startswith("KERNEL ")
                )
                assert Path(kernel_line.removeprefix("KERNEL ")).samefile(
                    sys.executable
                )
                print(
                    "\n".join(
                        line
                        for line in text.splitlines()
                        if not line.startswith("KERNEL ")
                    )
                )
                client.shutdown()
                assert process.wait(timeout=8) == 0
                print("Kernel separado encerrado, retorno 0")
            except (Empty, RuntimeError, subprocess.TimeoutExpired) as error:
                pytest.fail(
                    f"Falha no protocolo do kernel: {error}. {kernel_log.read_text(encoding='utf-8', errors='replace')}"
                )
            finally:
                try:
                    client.stop_channels()
                finally:
                    if process.poll() is None:
                        process.terminate()
                        try:
                            process.wait(timeout=4)
                        except subprocess.TimeoutExpired:
                            process.kill()
                            process.wait(timeout=4)
