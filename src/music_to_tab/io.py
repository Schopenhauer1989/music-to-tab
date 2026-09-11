"""JSON interchange for Symbolic Event Streams and pipeline results."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterable

from .arrangement import ArrangementResult
from .fingering import FingeringResult, validate_playable
from .model import SymbolicEvent


def read_events(path: str | Path) -> tuple[SymbolicEvent, ...]:
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    values: Iterable[dict[str, Any]] = payload["events"] if isinstance(payload, dict) else payload
    return tuple(SymbolicEvent.from_mapping(value) for value in values)


def write_result(
    path: str | Path,
    arrangement: ArrangementResult,
    fingering: FingeringResult,
) -> None:
    payload = {
        "schema_version": 1,
        "events": [event.to_dict() for event in arrangement.events],
        "dropped": list(arrangement.dropped),
        "frames": [
            {
                "start": frame.start,
                "notes": [
                    {
                        "pitch": note.event.pitch,
                        "start": note.event.start,
                        "end": note.event.end,
                        "string": note.string,
                        "fret": note.fret,
                    }
                    for note in frame.notes
                ],
            }
            for frame in fingering.frames
        ],
        "unresolved": [event.to_dict() for event in fingering.unresolved],
        "findings": list(validate_playable(fingering)),
    }
    Path(path).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
