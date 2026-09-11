"""Constrained dynamic-programming Guitar Fingering solver."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from math import inf
from typing import Iterable

from .model import SymbolicEvent


# String numbers are low-to-high: 0 is low E, 5 is high e.
STANDARD_TUNING = (40, 45, 50, 55, 59, 64)


@dataclass(frozen=True, slots=True)
class FingeredNote:
    event: SymbolicEvent
    string: int
    fret: int


@dataclass(frozen=True, slots=True)
class FingeringFrame:
    start: float
    notes: tuple[FingeredNote, ...]


@dataclass(frozen=True, slots=True)
class FingeringResult:
    frames: tuple[FingeringFrame, ...]
    unresolved: tuple[SymbolicEvent, ...]

    @property
    def is_playable(self) -> bool:
        return not self.unresolved


class FingeringError(ValueError):
    """Raised when solver configuration cannot produce a bounded solution."""


def _candidate_strings(
    event: SymbolicEvent,
    tuning: tuple[int, ...],
    max_fret: int,
) -> tuple[tuple[int, int], ...]:
    return tuple(
        (string, event.pitch - open_pitch)
        for string, open_pitch in enumerate(tuning)
        if 0 <= event.pitch - open_pitch <= max_fret
    )


def _frame_options(
    events: tuple[SymbolicEvent, ...],
    tuning: tuple[int, ...],
    max_fret: int,
    max_hand_span: int,
) -> tuple[tuple[tuple[tuple[int, int], ...], float], ...]:
    candidates = [_candidate_strings(event, tuning, max_fret) for event in events]
    if any(not choices for choices in candidates):
        return ()

    options: list[tuple[tuple[tuple[int, int], ...], float]] = []

    def visit(index: int, used: set[int], current: list[tuple[int, int]]) -> None:
        if index == len(candidates):
            frets = [fret for _, fret in current if fret > 0]
            if frets and max(frets) - min(frets) > max_hand_span:
                return
            # Prefer open strings, then lower positions, with a mild string-change cost.
            cost = sum(fret * 0.15 - (0.25 if fret == 0 else 0) for _, fret in current)
            cost += sum(abs(current[i][0] - current[i - 1][0]) * 0.05 for i in range(1, len(current)))
            options.append((tuple(current), cost))
            return
        for choice in candidates[index]:
            string, _ = choice
            if string in used:
                continue
            visit(index + 1, used | {string}, current + [choice])

    visit(0, set(), [])
    return tuple(options)


def _position(option: tuple[tuple[int, int], ...]) -> float:
    frets = [fret for _, fret in option if fret > 0]
    return sum(frets) / len(frets) if frets else 0.0


def solve_fingering(
    events: Iterable[SymbolicEvent],
    *,
    tuning: tuple[int, ...] = STANDARD_TUNING,
    max_fret: int = 20,
    max_hand_span: int = 4,
    onset_resolution: float = 0.025,
) -> FingeringResult:
    """Assign each event to a unique string/fret using a sequence-level cost."""

    if len(tuning) != 6:
        raise FingeringError("the current renderer requires six guitar strings")
    if max_fret < 0 or max_hand_span < 0:
        raise FingeringError("fret and hand-span limits must be non-negative")

    grouped: dict[int, list[SymbolicEvent]] = {}
    for event in events:
        event.validate()
        grouped.setdefault(round(event.start / onset_resolution), []).append(event)

    frames: list[tuple[float, tuple[SymbolicEvent, ...], tuple[tuple[tuple[int, int], ...], ...]]] = []
    unresolved: list[SymbolicEvent] = []
    for slot in sorted(grouped):
        frame_events = tuple(sorted(grouped[slot], key=lambda event: event.pitch))
        raw_options = _frame_options(frame_events, tuning, max_fret, max_hand_span)
        if not raw_options:
            unresolved.extend(frame_events)
            continue
        options = tuple(option for option, _ in raw_options)
        frames.append((min(event.start for event in frame_events), frame_events, options))

    if not frames:
        return FingeringResult((), tuple(unresolved))

    @lru_cache(maxsize=None)
    def best(frame_index: int, previous_index: int) -> tuple[float, tuple[int, ...]]:
        _, _, options = frames[frame_index]
        best_value = inf
        best_path: tuple[int, ...] = ()
        for option_index, option in enumerate(options):
            local = sum(fret * 0.15 - (0.25 if fret == 0 else 0) for _, fret in option)
            if previous_index >= 0:
                previous = frames[frame_index - 1][2][previous_index]
                local += abs(_position(option) - _position(previous)) * 0.8
                local += sum(abs(a[0] - b[0]) for a, b in zip(option, previous)) * 0.05
            if frame_index + 1 == len(frames):
                value, path = local, ()
            else:
                next_value, next_path = best(frame_index + 1, option_index)
                value, path = local + next_value, next_path
            if value < best_value:
                best_value, best_path = value, (option_index,) + path
        return best_value, best_path

    _, path = best(0, -1)
    result_frames: list[FingeringFrame] = []
    for (_, event_frame, options), option_index in zip(frames, path):
        option = options[option_index]
        notes = tuple(
            FingeredNote(event, string, fret)
            for event, (string, fret) in zip(event_frame, option)
        )
        result_frames.append(FingeringFrame(min(event.start for event in event_frame), notes))
    return FingeringResult(tuple(result_frames), tuple(unresolved))


def validate_playable(result: FingeringResult, *, max_hand_span: int = 4) -> tuple[str, ...]:
    """Return review findings without silently changing the generated part."""

    findings: list[str] = []
    if result.unresolved:
        findings.append(f"{len(result.unresolved)} event(s) have no legal string/fret assignment")
    for frame in result.frames:
        strings = [note.string for note in frame.notes]
        if len(strings) != len(set(strings)):
            findings.append(f"string collision at {frame.start:.3f}s")
        frets = [note.fret for note in frame.notes if note.fret > 0]
        if frets and max(frets) - min(frets) > max_hand_span:
            findings.append(f"hand span exceeds {max_hand_span} frets at {frame.start:.3f}s")
    return tuple(findings)
