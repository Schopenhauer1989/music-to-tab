"""Domain models for the boundary between learned transcription and glue code."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping


ROLES = {"melody", "bass", "harmony", "rhythm", "riff", "unknown"}


@dataclass(frozen=True, slots=True)
class SymbolicEvent:
    """A time-aligned event inferred by a Transcription stage.

    Times are seconds and pitches use MIDI note numbers. This object deliberately
    does not imply a Fingerstyle Arrangement or Guitar Fingering.
    """

    start: float
    end: float
    pitch: int
    role: str = "unknown"
    velocity: int = 80
    source: str = "unknown"
    confidence: float = 1.0

    @classmethod
    def from_mapping(cls, value: Mapping[str, Any]) -> "SymbolicEvent":
        event = cls(
            start=float(value["start"]),
            end=float(value["end"]),
            pitch=int(value["pitch"]),
            role=str(value.get("role", "unknown")),
            velocity=int(value.get("velocity", 80)),
            source=str(value.get("source", "unknown")),
            confidence=float(value.get("confidence", 1.0)),
        )
        event.validate()
        return event

    def validate(self) -> None:
        if self.start < 0:
            raise ValueError("event start must be non-negative")
        if self.end <= self.start:
            raise ValueError("event end must be greater than start")
        if not 0 <= self.pitch <= 127:
            raise ValueError("event pitch must be in MIDI range 0..127")
        if self.role not in ROLES:
            raise ValueError(f"unsupported event role: {self.role}")
        if not 0 <= self.velocity <= 127:
            raise ValueError("event velocity must be in MIDI range 0..127")
        if not 0 <= self.confidence <= 1:
            raise ValueError("event confidence must be in range 0..1")

    def to_dict(self) -> dict[str, Any]:
        return {
            "start": self.start,
            "end": self.end,
            "pitch": self.pitch,
            "role": self.role,
            "velocity": self.velocity,
            "source": self.source,
            "confidence": self.confidence,
        }
