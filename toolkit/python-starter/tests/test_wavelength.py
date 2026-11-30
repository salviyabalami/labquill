import pytest

from research_example import wavelength_nm_to_m


def test_visible_light():
    assert wavelength_nm_to_m(500) == pytest.approx(0.0000005, abs=1e-18)


@pytest.mark.parametrize("value", [0, -1, float("inf"), float("nan"), True, "500"])
def test_invalid_wavelength(value):
    with pytest.raises(ValueError):
        wavelength_nm_to_m(value)
