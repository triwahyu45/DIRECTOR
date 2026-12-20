#!/usr/bin/env python3
"""Validate an offline JSON shotlist and its timeline frame counts."""

import argparse
from decimal import Decimal
import json
from pathlib import Path
import sys


def number(value, label):
    if type(value) not in (int, Decimal):
        raise ValueError(f"{label} must be a JSON number")
    parsed = Decimal(value)
    if not parsed.is_finite():
        raise ValueError(f"{label} must be finite")
    return parsed


def validate(data):
    if not isinstance(data, dict):
        raise ValueError("timeline must be an object")
    fps = number(data.get("fps"), "fps")
    duration = number(data.get("duration_s"), "duration_s")
    shots = data.get("shots")
    if fps <= 0 or duration <= 0 or not isinstance(shots, list) or not shots:
        raise ValueError("fps, duration_s and a nonempty shots list are required")
    errors, warnings = [], []
    end = Decimal(0)
    total = 0
    expected = round(duration * fps)
    if expected <= 0:
        errors.append("timeline must contain at least one frame")
    for index, shot in enumerate(shots, 1):
        if not isinstance(shot, dict):
            raise ValueError(f"shot {index} must be an object")
        label = f"shot {index}"
        shot_id = shot.get("id")
        if type(shot_id) is not int and not (isinstance(shot_id, str) and shot_id.strip()):
            errors.append(f"{label}: missing or invalid id")
        start = number(shot.get("start_s"), f"{label} start_s")
        stop = number(shot.get("end_s"), f"{label} end_s")
        if start < 0 or stop <= start:
            errors.append(f"{label}: start must be nonnegative and length must be positive")
        if start != end:
            kind = "gap" if start > end else "overlap"
            errors.append(f"{label}: {kind} at {start}s (previous end {end}s)")
        grid_frames = round(stop * fps) - round(start * fps)
        frames = shot.get("frames", grid_frames)
        if type(frames) is not int or frames <= 0:
            errors.append(f"{label}: frame count must be a positive integer")
        else:
            total += frames
            if frames != grid_frames:
                errors.append(f"{label}: frame mismatch ({frames} declared, {grid_frames} on timeline)")
        move = shot.get("camera_move")
        if stop - start > Decimal("2.5") and (
            move is None or isinstance(move, str) and move.strip().casefold() in ("", "static")
        ):
            warnings.append(f"{label}: static hold longer than 2.5s")
        hook = shot.get("hook")
        if index == 1 and not (0 <= start < 3 and
                                (hook is True or isinstance(hook, str) and hook.strip())):
            warnings.append("shot 1: missing 0-3s hook")
        end = stop
    if end != duration:
        errors.append(f"last shot ends at {end}s, expected {duration}s")
    if total != expected:
        errors.append(f"total frame mismatch ({total} actual, {expected} expected)")
    return {"expected_frames": expected, "total_frames": total, "errors": errors, "warnings": warnings}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("timeline", type=Path)
    parser.add_argument("--strict", action="store_true", help="Treat creative warnings as failures.")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        data = json.loads(args.timeline.read_text(encoding="utf-8-sig"), parse_float=Decimal)
        result = validate(data)
    except (OSError, ValueError, ArithmeticError) as error:
        result = {"errors": [str(error)], "warnings": []}
    result["passed"] = not (result["errors"] or args.strict and result["warnings"])
    if args.json:
        print(json.dumps(result))
    else:
        status = "PASS" if result["passed"] else "FAIL"
        print(f"{status} | {result.get('total_frames', '?')}/{result.get('expected_frames', '?')} frames")
        for key in ("errors", "warnings"):
            for message in result[key]:
                print(f"{key[:-1]}: {message}")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
