"""Command-line interface for embedded-sense."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from embedded_sense.acquire import acquire_lines, read_playback, write_csv
from embedded_sense.calibration import two_point_calibration
from embedded_sense.errors import SenseError
from embedded_sense.frame import encode_frame, parse_frame


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="embedded-sense",
        description="Parse, calibrate, and log low-voltage sensor frames.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    encode = sub.add_parser("encode", help="encode one sample frame")
    encode.add_argument("--sequence", type=int, required=True)
    encode.add_argument("--adc", type=int, required=True)
    encode.add_argument("--millivolts", type=int, required=True)

    parse = sub.add_parser("parse", help="parse one sample frame")
    parse.add_argument("frame")

    log = sub.add_parser("log", help="calibrate a playback file and write CSV")
    log.add_argument("playback", type=Path)
    log.add_argument("--output", type=Path, required=True)
    log.add_argument("--raw-low-mv", type=float, required=True)
    log.add_argument("--ref-low", type=float, required=True)
    log.add_argument("--raw-high-mv", type=float, required=True)
    log.add_argument("--ref-high", type=float, required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "encode":
            print(encode_frame(args.sequence, args.adc, args.millivolts))
            return 0
        if args.command == "parse":
            frame = parse_frame(args.frame)
            print(json.dumps(frame.__dict__, indent=2))
            return 0
        if args.command == "log":
            calibration = two_point_calibration(
                args.raw_low_mv, args.ref_low, args.raw_high_mv, args.ref_high
            )
            samples, errors = acquire_lines(read_playback(args.playback), calibration)
            write_csv(args.output, samples)
            print(json.dumps({"samples": len(samples), "errors": errors}, indent=2))
            return 1 if errors else 0
    except SenseError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    parser.error(f"unknown command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
