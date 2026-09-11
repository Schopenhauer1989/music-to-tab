"""Small, dependency-free ASCII TAB renderer for early pipeline review."""

from __future__ import annotations

from .fingering import FingeringResult


def render_ascii(result: FingeringResult, *, column_width: int = 4) -> str:
    if column_width < 2:
        raise ValueError("column_width must be at least 2")
    labels = ("e", "B", "G", "D", "A", "E")
    columns: list[str] = []
    for frame in result.frames:
        by_string = {note.string: str(note.fret) for note in frame.notes}
        columns.append(
            "".join(value.center(column_width, "-") for value in (by_string.get(i, "") for i in range(5, -1, -1)))
        )
    body = [f"{label}|{''.join(column[i * column_width:(i + 1) * column_width] for column in columns)}|" for i, label in enumerate(labels)]
    if result.frames:
        times = " ".join(f"{frame.start:.3f}" for frame in result.frames)
        body.insert(0, f"# time(s): {times}")
    if result.unresolved:
        body.append(f"# review: {len(result.unresolved)} unresolved event(s)")
    return "\n".join(body) + "\n"
