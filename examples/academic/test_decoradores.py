"""Decoradores sobre operações de consulta sintéticas, com relógio controlado."""

from collections import deque
from concurrent.futures import ThreadPoolExecutor, TimeoutError
from functools import lru_cache, wraps
from threading import Event

import pytest

__all__ = ["uppercase"]


def registrar(label, events):
    """Registra entrada e saída preservando assinatura, retorno e exceções."""

    def decorate(fn):
        @wraps(fn)
        def run(*args, **kwargs):
            events.append((label, "entrada"))
            try:
                return fn(*args, **kwargs)
            finally:
                events.append((label, "saida"))

        return run

    return decorate


def retry(times, interval, wait):
    """Repete só falha transitória e propaga a exceção final."""

    def decorate(fn):
        @wraps(fn)
        def run(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return fn(*args, **kwargs)
                except OSError:
                    if attempt == times:
                        raise
                    wait(interval)

        return run

    return decorate


def limit(calls, window, clock):
    """Controla o número de chamadas em uma janela monotônica."""

    def decorate(fn):
        used = deque()

        @wraps(fn)
        def run(*args, **kwargs):
            now = clock()
            while used and now - used[0] >= window:
                used.popleft()
            if len(used) >= calls:
                raise RuntimeError("janela cheia")
            used.append(now)
            return fn(*args, **kwargs)

        return run

    return decorate


def caller_timeout(executor, seconds):
    """Limita a espera do chamador e deixa o executor controlar a tarefa."""

    def decorate(fn):
        @wraps(fn)
        def run(*args, **kwargs):
            return executor.submit(fn, *args, **kwargs).result(timeout=seconds)

        return run

    return decorate


def uppercase(fn):
    """Converte o retorno textual em maiúsculas."""

    @wraps(fn)
    def run(*args, **kwargs):
        return fn(*args, **kwargs).upper()

    return run


def test_cache_composicao_e_metadados():
    from inspect import signature, unwrap

    calls, events, times, durations = [], [], iter((1, 4, 10, 12, 20, 25, 26, 27)), []

    def timed(fn):
        @wraps(fn)
        def invoke(*args, **kwargs):
            start = next(times)
            try:
                return fn(*args, **kwargs)
            finally:
                durations.append(next(times) - start)

        return invoke

    def value(key, *, unit="BRL/L"):
        """Consulta um preço fictício."""
        calls.append(key)
        return f"{key}/{unit}"

    cached = lru_cache()(value)
    logged = registrar("log", events)(cached)
    wrapped = timed(logged)
    wrapped.limpar_cache = cached.cache_clear
    assert wrapped(1, unit="L") == wrapped(1, unit="L") == "1/L"
    assert signature(wrapped) == signature(value) and unwrap(wrapped) is value
    assert wrapped.__name__ == value.__name__ and wrapped.__doc__ == value.__doc__
    assert calls == [1] and cached.cache_info().hits == 1
    wrapped.limpar_cache()
    assert wrapped(1, unit="L") == "1/L" and calls == [1, 1]
    assert wrapped(2) == "2/BRL/L" and calls == [1, 1, 2]
    assert events == [("log", "entrada"), ("log", "saida")] * 4
    assert durations == [3, 2, 5, 1]


@pytest.mark.parametrize(("attempts", "delay"), [(2, 0.1), (3, 0.2)])
def test_retry(attempts, delay):
    pauses, calls = [], []

    @retry(attempts, delay, pauses.append)
    def occasionally(flag):
        calls.append(flag)
        if flag == "permanent":
            raise ValueError("inválido")
        if flag == "always" or len(calls) < attempts:
            raise OSError(f"tentativa {len(calls)}")
        return 10

    assert occasionally("transient") == 10
    assert len(calls) == attempts and pauses == [delay] * (attempts - 1)
    pauses.clear()
    with pytest.raises(OSError, match=f"tentativa {2 * attempts}"):
        occasionally("always")
    assert pauses == [delay] * (attempts - 1)
    with pytest.raises(ValueError, match="inválido"):
        occasionally("permanent")
    assert len(calls) == 2 * attempts + 1 and pauses == [delay] * (attempts - 1)


def test_janela_de_chamadas():
    times = iter((0, 1, 2, 10, 21))
    called = []
    run = limit(2, 10, lambda: next(times))(called.append)
    run("A")
    run("B")
    with pytest.raises(RuntimeError, match="janela cheia"):
        run("C")
    run("D")
    run("E")
    assert called == ["A", "B", "D", "E"]


def test_timeout_sem_cancelamento():
    entered, release, done = Event(), Event(), Event()

    def blocked():
        entered.set()
        release.wait()
        done.set()

    with ThreadPoolExecutor(max_workers=1) as workers:
        try:
            assert caller_timeout(workers, 1)(lambda: 42)() == 42
            with pytest.raises(TimeoutError):
                caller_timeout(workers, 0.01)(blocked)()
            assert entered.wait(1) and not done.is_set()
        finally:
            release.set()
        assert done.wait(1)


def test_maiusculas_e_excecao_decorada():
    assert __all__ == ["uppercase"]
    events = []

    @registrar("transformacao", events)
    @uppercase
    def city(value):
        if not value:
            raise ValueError("rótulo obrigatório")
        return value

    assert city("São Luís") == "SÃO LUÍS"
    with pytest.raises(ValueError, match="rótulo obrigatório"):
        city("")
    assert events == [("transformacao", "entrada"), ("transformacao", "saida")] * 2
