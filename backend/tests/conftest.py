import pytest

from text2sql_harness.benchmarks.sample_generator import load_sample_data


@pytest.fixture(autouse=True)
def sample_data():
    load_sample_data()
    yield
