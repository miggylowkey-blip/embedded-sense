# Wave 2 completion report: embedded-sense

Date: 29 December 2026

## Project description

Low-voltage instrumentation laboratory for framed acquisition, calibration, and logging.

## Implemented features

- CRC-protected serial frames
- Arduino firmware sketch
- Host parser, calibration, gap detection, CSV logging
- Playback mode for use without hardware

## Tests executed

```sh
python -m pytest -q
```

## Actual test results

7 pytest tests passed.

Firmware compile was not executed: no AVR toolchain was available on the build host. No physical measurements are claimed.

## Remaining limitations

Live serial capture is not implemented. The firmware assumes a 5.000 V conversion constant.

## Next development milestone

Wave 3 remains blocked until Wave 2 is accepted.
