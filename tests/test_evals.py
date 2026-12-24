from evals.run import CASES
from tests.test_week import NoModel


def test_interim_failure_cases(tmp_path):
    for name, case in CASES.items():
        assert case(str(tmp_path / name), NoModel()), name
