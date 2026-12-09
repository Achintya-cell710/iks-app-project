"""Shared helpers for working with circular angular measurements."""

import math


def normalize_degrees(angle: float) -> float:
    """Normalize an angle to the interval [0, 360).

    Args:
        angle: An angle in degrees. Negative values and values above one
            revolution are allowed.

    Raises:
        ValueError: If the angle is NaN or infinite.
    """
    if not math.isfinite(angle):
        raise ValueError("Angle must be a finite number.")

    return angle % 360.0
