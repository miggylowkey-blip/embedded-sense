"""Two-point linear calibration for a low-voltage analog channel."""

from __future__ import annotations

from dataclasses import dataclass

from embedded_sense.errors import CalibrationError


@dataclass(frozen=True)
class LinearCalibration:
    scale: float
    offset: float

    def apply(self, millivolts: float) -> float:
        return self.offset + self.scale * millivolts


def two_point_calibration(
    raw_low_mv: float,
    ref_low: float,
    raw_high_mv: float,
    ref_high: float,
) -> LinearCalibration:
    if raw_high_mv == raw_low_mv:
        raise CalibrationError("calibration points must use distinct raw readings")
    scale = (ref_high - ref_low) / (raw_high_mv - raw_low_mv)
    offset = ref_low - scale * raw_low_mv
    return LinearCalibration(scale=scale, offset=offset)
