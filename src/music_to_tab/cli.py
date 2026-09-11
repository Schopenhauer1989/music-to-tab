"""Command line entry point for the deterministic Music-to-Tab core."""

from __future__ import annotations

import argparse
import json
import sys

from .arrangement import reduce_events
from .fingering import solve_fingering, validate_playable
from .io import read_events, write_result
from .render import render_ascii


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Reduce Symbolic Event Stream JSON to guitar TAB")
    subparsers = parser.add_subparsers(dest="command", required=True)
    for command in ("arrange", "tab", "validate"):
        subparser = subparsers.add_parser(command)
        subparser.add_argument("input", help="JSON event stream")
        subparser.add_argument("output", nargs="?", help="output JSON or ASCII TAB")
        subparser.add_argument("--max-polyphony", type=int, default=4)
        subparser.add_argument("--max-fret", type=int, default=20)
        subparser.add_argument("--max-hand-span", type=int, default=4)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    events = read_events(args.input)
    arrangement = reduce_events(events, max_polyphony=args.max_polyphony)
    fingering = solve_fingering(
        arrangement.events,
        max_fret=args.max_fret,
        max_hand_span=args.max_hand_span,
    )
    findings = validate_playable(fingering, max_hand_span=args.max_hand_span)

    if args.command == "arrange":
        if not args.output:
            raise SystemExit("arrange requires an output JSON path")
        write_result(args.output, arrangement, fingering)
    elif args.command == "tab":
        output = render_ascii(fingering)
        if args.output:
            with open(args.output, "w", encoding="utf-8") as handle:
                handle.write(output)
        else:
            print(output, end="")
    else:
        print(json.dumps({"playable": not findings, "findings": findings}, indent=2))

    return 0 if not findings else 2


if __name__ == "__main__":
    sys.exit(main())
