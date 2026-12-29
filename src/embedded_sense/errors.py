"""Domain errors for embedded-sense."""


class SenseError(Exception):
    """Base error for expected acquisition failures."""


class FrameError(SenseError):
    """Raised when a serial frame is malformed or fails CRC."""


class CalibrationError(SenseError):
    """Raised when calibration inputs are invalid."""
