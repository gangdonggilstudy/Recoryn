"""Root R2 reviewer pytest plugin: --rcy-rep N repeats every collected test N times
in one process (own implementation; pytest-repeat is not installed)."""
from __future__ import annotations

import pytest


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption("--rcy-rep", type=int, default=1)


@pytest.fixture
def rcy_rep_step(request: pytest.FixtureRequest) -> int:
    return int(request.param)


def pytest_generate_tests(metafunc: pytest.Metafunc) -> None:
    count = metafunc.config.getoption("--rcy-rep")
    if count > 1:
        metafunc.fixturenames.append("rcy_rep_step")
        metafunc.parametrize(
            "rcy_rep_step", range(count), indirect=True, ids=[f"rep{i:02d}" for i in range(count)]
        )
