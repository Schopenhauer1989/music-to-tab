"""A conservative, explainable first-pass Fingerstyle Arrangement reducer."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from typing import Iterable

from .model import SymbolicEvent


ROLE_PRIORITY = {
    "melody": 100,
    "riff": 90,
    "bass": 80,
    "harmony": 60,
    "rhythm": 40,
    "unknown": 20,
}


@dataclass(frozen=True, slots=True)
class ArrangementResult:
    """Selected events plus an auditable list of reduction decisions."""

    events: tuple[SymbolicEvent, ...]
    dropped: tuple[dict[str, str], ...]


def _score(event: SymbolicEvent) -> tuple[float, float, float, float]:
    return (
        ROLE_PRIORITY[event.role],
        event.confidence,
        event.velocity / 127,
        event.pitch / 127,
    )


def reduce_events(
    events: Iterable[SymbolicEvent],
    *,
    max_polyphony: int = 4,
    onset_resolution: float = 0.025,
) -> ArrangementResult:
    """Reduce a multitrack event stream into a bounded guitar part.

    Events are grouped by near-equal onset, duplicate pitches are collapsed, and
    only the highest-ranked candidates survive each onset. Decisions are kept in
    ``dropped`` so hard reductions are visible to a later review pass.
    """

    if max_polyphony < 1:
        raise ValueError("max_polyphony must be positive")
    if onset_resolution <= 0:
        raise ValueError("onset_resolution must be positive")

    grouped: dict[int, list[SymbolicEvent]] = defaultdict(list)
    for event in events:
        event.validate()
        grouped[round(event.start / onset_resolution)].append(event)

    selected: list[SymbolicEvent] = []
    dropped: list[dict[str, str]] = []
    for slot in sorted(grouped):
        candidates = sorted(grouped[slot], key=_score, reverse=True)
        by_pitch: dict[int, SymbolicEvent] = {}
        for event in candidates:
            current = by_pitch.get(event.pitch)
            if current is None:
                by_pitch[event.pitch] = event
            else:
                dropped.append(
                    {
                        "reason": "duplicate_pitch",
                        "pitch": str(event.pitch),
                        "source": event.source,
                    }
                )

        ranked = sorted(by_pitch.values(), key=_score, reverse=True)
        selected.extend(ranked[:max_polyphony])
        for event in ranked[max_polyphony:]:
            dropped.append(
                {
                    "reason": "polyphony_limit",
                    "pitch": str(event.pitch),
                    "source": event.source,
                }
            )

    selected.sort(key=lambda event: (event.start, event.pitch))
    return ArrangementResult(tuple(selected), tuple(dropped))
