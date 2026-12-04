#!/usr/bin/env python3
"""Subtract already retained input-to-artifact pairs from a successful Lake 4.33.1 output map."""
import argparse
import json
from pathlib import Path

from probe import read_map


def delta(current, previous, output):
    known = {}
    for path in previous:
        for key, artifact in read_map(path).items():
            if key in known and known[key] != artifact:
                raise ValueError(f'Conflicting checkpoint records for {key} in {path}')
            known[key] = artifact
    result = {}
    for key, artifact in read_map(current).items():
        if key not in known:
            result[key] = artifact
        elif known[key] != artifact:
            raise ValueError(f'Artifact changed for the same recorded input {key}: {known[key]} vs {artifact}')
    with output.open('x') as file:
        print(json.dumps('2026-03-17'), file=file)
        for key, artifact in sorted(result.items()):
            print(json.dumps([key, artifact], separators=(',', ':')), file=file)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('current', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('previous', nargs='*', type=Path)
    args = parser.parse_args()
    delta(args.current, args.previous, args.output)
