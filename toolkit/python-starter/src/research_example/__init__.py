"""A small example of a unit conversion with an explicit scientific domain."""

import math


def wavelength_nm_to_m(wavelength_nm: float) -> float:
    """Convert a finite, positive wavelength from nanometres to metres."""
    if isinstance(wavelength_nm, bool) or not isinstance(wavelength_nm, (int, float)):
        raise ValueError("wavelength must be numeric")
    if not math.isfinite(wavelength_nm) or wavelength_nm <= 0:
        raise ValueError("wavelength must be finite and positive")
    return wavelength_nm * 1e-9
