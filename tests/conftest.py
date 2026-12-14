# Common pytest fixtures for all test modules
from pathlib import Path

import pint
import pytest

from ucumvert import (
    PintUcumRegistry,
    UcumToPintStrTransformer,
    UcumToPintTransformer,
)
from ucumvert.parser import get_ucum_parser


@pytest.fixture(scope="session")
def ucum_parser():
    """Parse function as fixture for faster tests"""
    return get_ucum_parser()


@pytest.fixture(scope="session")
def ureg_std():
    return pint.UnitRegistry()


@pytest.fixture(scope="session")
def transform_std(ureg_std):
    return UcumToPintTransformer(ureg_std).transform


@pytest.fixture(scope="session")
def ureg_ucumvert():
    defdir = Path(__file__).resolve().parents[1] / "src" / "ucumvert"
    ureg = pint.UnitRegistry()
    ureg.load_definitions(defdir / "pint_ucum_defs.txt")
    return ureg


@pytest.fixture(scope="session")
def transform_ucum_pint(ureg_ucumvert):
    return UcumToPintTransformer(ureg_ucumvert).transform


@pytest.fixture(scope="session")
def transform_ucum_str(ureg_ucumvert):
    return UcumToPintStrTransformer(ureg_ucumvert).transform


@pytest.fixture(scope="session")
def pint_ucum_registry():
    return PintUcumRegistry()
