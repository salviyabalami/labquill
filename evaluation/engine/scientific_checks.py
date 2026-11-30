"""Private pytest session for comparing serialized observations on the trusted host."""
import json
import os
from pathlib import Path
import sys


def test_observation(observation, request):
    from evaluation.engine.evaluator import verdict
    outcome = observation["outcome"]
    if outcome == "observed":
        outcome = verdict(observation["task"], observation["values"], observation["case"]["vectors"])
    request.node.user_properties.append(("verdict", [observation["case"]["id"], outcome]))
    assert outcome == "passed"


def main(directory: Path) -> None:
    # Isolated interpreter, explicit source/config, no ambient pytest plugins or conftest.
    os.environ["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
    os.environ.pop("PYTEST_ADDOPTS", None)
    os.environ.pop("PYTEST_PLUGINS", None)
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    import pytest

    observations = json.loads((directory / "observations.json").read_bytes())
    outcomes = {}

    class Cases:
        def pytest_generate_tests(self, metafunc):
            metafunc.parametrize("observation", observations, ids=[r["case"]["id"] for r in observations])

        def pytest_runtest_logreport(self, report):
            if report.when == "call":
                for key, value in report.user_properties:
                    if key == "verdict":
                        case_id, outcome = value
                        if report.passed != (outcome == "passed"):
                            raise ValueError("inconsistent pytest verdict")
                        outcomes[case_id] = outcome

    result = pytest.main(["-q", "--tb=no", "--noconftest", "-p", "no:cacheprovider", "-c", os.devnull,
                          "--rootdir", str(directory), str(Path(__file__).resolve())], plugins=[Cases()])
    if result not in (0, 1) or len(outcomes) != len(observations):
        raise RuntimeError("private pytest session did not score every case")
    (directory / "outcomes.json").write_text(json.dumps(outcomes))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
