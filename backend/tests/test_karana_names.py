"""Tests for the traditional 60-position Karana sequence."""
import pytest
from app.calculations.karana_names import karana_name_from_index

def test_first_fixed_karana():
    assert karana_name_from_index(1) == "Kimstughna"

@pytest.mark.parametrize("index,name", [
    (2, "Bava"), (3, "Balava"), (4, "Kaulava"), (5, "Taitila"),
    (6, "Gara"), (7, "Vanija"), (8, "Vishti"), (9, "Bava"),
    (57, "Vishti"), (58, "Shakuni"), (59, "Chatushpada"), (60, "Naga"),
])
def test_sequence(index, name):
    assert karana_name_from_index(index) == name

@pytest.mark.parametrize("index", [0, 61, -1, 1.5, True])
def test_rejects_invalid_index(index):
    with pytest.raises(ValueError):
        karana_name_from_index(index)
