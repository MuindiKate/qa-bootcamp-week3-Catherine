# Code-along: Tech With Tim pytest tutorial
# A test is a function starting with test_. assert checks a condition is True.
import pytest
from basics import get_weather, add, divide, is_prime


# --- Writing your first test and assertion (1:45) ---
def test_get_weather():
    assert get_weather(21) == "hot"
    assert get_weather(15) == "cold"


# --- More assertions (9:35) ---
def test_add():
    assert add(2, 3) == 5
    assert add(-1, 1) == 0, "Adding a negative and a positive should work"
    assert add(0, 0) == 0, "0 + 0 should be 0"


def test_divide():
    assert divide(10, 2) == 5


def test_divide_by_zero():
    # the test passes only if this exact error is raised
    with pytest.raises(ValueError, match="Cannot divide by zero"):
        divide(10, 0)


# --- Parameterized testing (18:20) ---
@pytest.mark.parametrize("num, expected", [
    (1, False),
    (2, True),
    (3, True),
    (4, False),
    (17, True),
    (18, False),
    (31, True),
    (25, False),
])
def test_is_prime(num, expected):
    assert is_prime(num) == expected
