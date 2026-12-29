from pathlib import Path

import pytest

from embedded_sense.acquire import acquire_lines, write_csv
from embedded_sense.calibration import two_point_calibration
from embedded_sense.cli import main
from embedded_sense.crc import crc16_ccitt
from embedded_sense.errors import CalibrationError, FrameError
from embedded_sense.frame import encode_frame, parse_frame


def test_crc_known_vector() -> None:
    # CRC-16/CCITT-FALSE of "123456789" is 0x29B1.
    assert crc16_ccitt(b"123456789") == 0x29B1


def test_encode_parse_round_trip() -> None:
    frame = encode_frame(7, 512, 2500)
    parsed = parse_frame(frame)
    assert parsed.sequence == 7
    assert parsed.adc == 512
    assert parsed.millivolts == 2500


def test_crc_mismatch_is_rejected() -> None:
    frame = encode_frame(1, 10, 50)
    broken = frame[:-1] + ("0" if frame[-1] != "0" else "1")
    with pytest.raises(FrameError, match="CRC mismatch"):
        parse_frame(broken)


def test_two_point_calibration() -> None:
    calibration = two_point_calibration(1000, 0.0, 3000, 10.0)
    assert calibration.apply(1000) == pytest.approx(0.0)
    assert calibration.apply(3000) == pytest.approx(10.0)
    assert calibration.apply(2000) == pytest.approx(5.0)


def test_identical_calibration_points_rejected() -> None:
    with pytest.raises(CalibrationError):
        two_point_calibration(1000, 0.0, 1000, 10.0)


def test_acquisition_detects_gaps_and_bad_frames(tmp_path: Path) -> None:
    lines = [
        encode_frame(0, 0, 0),
        encode_frame(1, 205, 1000),
        encode_frame(3, 410, 2000),
        "garbage",
    ]
    calibration = two_point_calibration(0, 0.0, 5000, 5.0)
    samples, errors = acquire_lines(lines, calibration)
    assert len(samples) == 3
    assert samples[2].gap_before is True
    assert errors
    output = tmp_path / "samples.csv"
    write_csv(output, samples)
    assert "gap_before" in output.read_text(encoding="utf-8")


def test_cli_log_playback(tmp_path: Path) -> None:
    playback = tmp_path / "playback.txt"
    playback.write_text(
        "\n".join([encode_frame(0, 0, 0), encode_frame(1, 512, 2500)]) + "\n",
        encoding="utf-8",
    )
    output = tmp_path / "out.csv"
    assert (
        main(
            [
                "log",
                str(playback),
                "--output",
                str(output),
                "--raw-low-mv",
                "0",
                "--ref-low",
                "0",
                "--raw-high-mv",
                "5000",
                "--ref-high",
                "5",
            ]
        )
        == 0
    )
    assert output.is_file()
