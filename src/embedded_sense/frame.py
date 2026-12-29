"""Serial frame encoding and parsing.

Frame format:
    $ES,<seq>,<adc>,<millivolts>*<crc>
where crc is the CRC-16/CCITT-FALSE of the payload between $ and *.
"""

from __future__ import annotations

from dataclasses import dataclass

from embedded_sense.crc import crc16_ccitt
from embedded_sense.errors import FrameError

PREFIX = "$ES,"


@dataclass(frozen=True)
class SampleFrame:
    sequence: int
    adc: int
    millivolts: int


def encode_frame(sequence: int, adc: int, millivolts: int) -> str:
    if sequence < 0 or adc < 0 or millivolts < 0:
        raise FrameError("sequence, adc, and millivolts must be non-negative")
    payload = f"ES,{sequence},{adc},{millivolts}"
    crc = crc16_ccitt(payload.encode("ascii"))
    return f"${payload}*{crc:04X}"


def parse_frame(line: str) -> SampleFrame:
    text = line.strip()
    if not text.startswith("$") or "*" not in text:
        raise FrameError("frame must look like $ES,<seq>,<adc>,<millivolts>*<crc>")
    body, crc_text = text[1:].split("*", 1)
    if not body.startswith("ES,"):
        raise FrameError("unsupported frame prefix")
    try:
        expected = int(crc_text, 16)
    except ValueError as exc:
        raise FrameError("CRC field is not hexadecimal") from exc
    actual = crc16_ccitt(body.encode("ascii"))
    if actual != expected:
        raise FrameError(f"CRC mismatch: expected {expected:04X}, got {actual:04X}")
    parts = body.split(",")
    if len(parts) != 4:
        raise FrameError("frame payload must contain four fields")
    try:
        sequence = int(parts[1])
        adc = int(parts[2])
        millivolts = int(parts[3])
    except ValueError as exc:
        raise FrameError("sequence, adc, and millivolts must be integers") from exc
    if sequence < 0 or not 0 <= adc <= 1023 or millivolts < 0:
        raise FrameError("frame values are outside the accepted range")
    return SampleFrame(sequence, adc, millivolts)
