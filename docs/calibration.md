# Calibration worksheet

This worksheet is for an isolated low-voltage analog channel. It is not a
physical measurement record.

## Assumed hardware

- Arduino-class board with a 10-bit ADC
- Sensor output within the board I/O voltage
- Common ground between sensor and board
- No mains, battery packs above the board rating, or exposed live conductors

## Two-point procedure

1. Apply a known low reference and record the reported millivolt value.
2. Apply a known high reference and record the reported millivolt value.
3. Compute scale and offset:

```text
scale  = (ref_high - ref_low) / (raw_high_mv - raw_low_mv)
offset = ref_low - scale * raw_low_mv
calibrated = offset + scale * measured_mv
```

4. Check a midpoint reference if one is available.
5. Record whether the check used playback data or a physical board.

## Status of this repository

The committed playback files and tests use synthetic frames. No physical
measurement is claimed in this Wave 2 release.
