"""Acquisition, gap detection, and CSV logging."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from embedded_sense.calibration import LinearCalibration
from embedded_sense.errors import FrameError
from embedded_sense.frame import SampleFrame, parse_frame


@dataclass
class LoggedSample:
    sequence: int
    adc: int
    millivolts: int
    calibrated: float
    gap_before: bool


def acquire_lines(
    lines: Iterable[str],
    calibration: LinearCalibration,
) -> tuple[list[LoggedSample], list[str]]:
    samples: list[LoggedSample] = []
    errors: list[str] = []
    previous: int | None = None
    for line_number, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        try:
            frame = parse_frame(line)
        except FrameError as exc:
            errors.append(f"line {line_number}: {exc}")
            continue
        gap = previous is not None and frame.sequence != previous + 1
        samples.append(
            LoggedSample(
                sequence=frame.sequence,
                adc=frame.adc,
                millivolts=frame.millivolts,
                calibrated=calibration.apply(frame.millivolts),
                gap_before=gap,
            )
        )
        previous = frame.sequence
    return samples, errors


def write_csv(path: Path, samples: list[LoggedSample]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["sequence", "adc", "millivolts", "calibrated", "gap_before"])
        for sample in samples:
            writer.writerow(
                [
                    sample.sequence,
                    sample.adc,
                    sample.millivolts,
                    f"{sample.calibrated:.6f}",
                    int(sample.gap_before),
                ]
            )


def read_playback(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8").splitlines()
