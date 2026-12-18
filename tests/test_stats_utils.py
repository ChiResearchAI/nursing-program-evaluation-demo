import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from stats_utils import suppress_small_cells, two_proportion_test, wilson_ci  # noqa: E402


def test_wilson_bounds():
    lo, hi = wilson_ci(236, 257)
    assert 0.87 < lo < 0.92 < hi < 0.95


def test_primary_and_complementary_suppression():
    out = suppress_small_cells({"A": 120, "B": 7, "C": 40, "D": 55})
    assert out["B"] is None and out["C"] is None and out["A"] == 120


def test_no_suppression_when_all_large():
    assert suppress_small_cells({"A": 10, "B": 30}) == {"A": 10, "B": 30}


def test_two_proportion_zero_difference():
    diff, p, _ = two_proportion_test(50, 100, 50, 100)
    assert diff == 0 and p == 1.0


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
    print("all tests passed")
