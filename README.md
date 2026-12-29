# embedded-sense

Low-voltage instrumentation laboratory for framed sensor acquisition,
two-point calibration, and host-side data logging.

## Purpose

Demonstrate a complete acquisition path: a microcontroller emits CRC-protected
samples, the host rejects corrupt frames, calibration converts raw millivolts
into engineering units, and a CSV log records gaps.

## Problem

Raw ADC prints are easy to collect and hard to trust. Dropped serial lines,
corrupted frames, and uncalibrated counts produce numbers that look precise
and are not.

## Features

- CRC-16/CCITT-FALSE serial frames
- Arduino firmware sketch for isolated analog reads
- Host parser with range and CRC checks
- Two-point linear calibration
- Sequence-gap detection
- Playback mode when no board is attached
- CSV logging

## Architecture

```text
firmware sketch -> serial frames -> parser/CRC -> calibration -> CSV log
                                      ^
                                      |
                               playback file
```

## Technologies

- Python 3.11+
- Arduino C++
- pytest
- GitHub Actions

## Installation

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -e ".[dev]"
```

## Configuration

Calibration points are CLI flags. See `docs/calibration.md`.

## Usage

```sh
embedded-sense encode --sequence 1 --adc 512 --millivolts 2500
embedded-sense log examples/playback.txt --output logs/samples.csv \
  --raw-low-mv 0 --ref-low 0 --raw-high-mv 5000 --ref-high 5
```

`examples/playback.txt` is generated from the encoder so CRC values stay valid.
If no board is attached, use playback. Firmware is in
`firmware/analog_logger/analog_logger.ino`.

## Testing

```sh
python -m pytest
```

The suite checks a CRC known vector, frame round-trip, CRC rejection,
calibration math, gap detection, malformed frames, and CSV logging.

## Safety

Keep all hardware work at isolated low voltage within the board rating. This
repository does not describe mains wiring. No physical measurements are claimed
unless a later revision records them separately.

## Limitations

- Firmware compile was not executed in this release because no AVR toolchain
  was available on the build host.
- The sketch assumes a 5.000 V reference conversion; a 3.3 V board needs that
  constant changed and documented.
- Serial port capture from live hardware is not included yet.

## Development status

Wave 2 intermediate release. Host tools and synthetic playback are verified.
Physical acquisition is not claimed.

## Future improvements

- Live serial capture
- 3.3 V board profile
- Optional comparison against a calibrated meter
