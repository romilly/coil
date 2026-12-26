import shutil

import pytest
from hamcrest import assert_that, equal_to

from coil.adapters.qemu_runner import QemuRunner
from tests.shared_programs import RUNS

pytestmark = pytest.mark.skipif(
    shutil.which("qemu-system-riscv32") is None, reason="QEMU is not installed"
)

# Each call to churn makes four cells of garbage, or 32 bytes.
CHURN = "(defn churn [n] (if (= n 0) 0 (do (list 1 2 3 4) (churn (- n 1)))))"


@pytest.fixture(scope="module")
def runner() -> QemuRunner:
    return QemuRunner(heap_size="32K")


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("(churn 20000)", "0"),
        ("(def kept '(1 (a b) 2)) (churn 5000) kept", "(1 (a b) 2)"),
        ("(let [kept '(1 (a b) 2)] (churn 5000) kept)", "(1 (a b) 2)"),
        (
            "(def add (let [x '(1 2)] (fn [y] (cons y x)))) (churn 5000) (add 0)",
            "(0 1 2)",
        ),
        (
            "(let [x '(1 2) two (list x x)]"
            " (churn 5000)"
            " (= (first two) (first (rest two)) x))",
            "true",
        ),
        ("(defn grow [items] (grow (cons 1 items))) (grow '())", "error"),
    ],
)
def test_small_heap_is_reused(
    source: str, expected: str, runner: QemuRunner
) -> None:
    assert_that(runner.run(f"{CHURN} {source}"), equal_to(expected))


@pytest.fixture(scope="module")
def eager_runner() -> QemuRunner:
    """Collect garbage whenever a cell is made, so that no mistake can hide."""
    return QemuRunner(always_collect=True)


@pytest.mark.parametrize(("source", "input_text"), RUNS)
def test_programs_survive_constant_collection(
    source: str, input_text: str, eager_runner: QemuRunner
) -> None:
    output = eager_runner.run(source, input_text)
    assert_that(output, equal_to(RUNS[source, input_text]))
