import json

from music_to_tab.arrangement import reduce_events
from music_to_tab.fingering import solve_fingering, validate_playable
from music_to_tab.model import SymbolicEvent
from music_to_tab.render import render_ascii


def test_reducer_prioritises_melody_and_keeps_auditable_drops():
    events = [
        SymbolicEvent(0, 1, 64, "melody"),
        SymbolicEvent(0, 1, 60, "harmony"),
        SymbolicEvent(0, 1, 55, "bass"),
        SymbolicEvent(0, 1, 48, "rhythm"),
        SymbolicEvent(0, 1, 43, "unknown"),
    ]
    result = reduce_events(events, max_polyphony=3)
    assert [event.pitch for event in result.events] == [55, 60, 64]
    assert len(result.dropped) == 2


def test_fingering_has_unique_strings_and_is_playable():
    events = [
        SymbolicEvent(0, 1, 40, "bass"),
        SymbolicEvent(0, 1, 52, "harmony"),
        SymbolicEvent(0, 1, 64, "melody"),
    ]
    result = solve_fingering(events)
    assert result.is_playable
    assert not validate_playable(result)
    assert len({note.string for note in result.frames[0].notes}) == 3


def test_unreachable_pitch_is_preserved_for_review():
    result = solve_fingering([SymbolicEvent(0, 1, 100, "melody")], max_fret=12)
    assert not result.is_playable
    assert len(result.unresolved) == 1
    assert "no legal" in validate_playable(result)[0]


def test_ascii_renderer_exposes_notes_and_review_queue():
    result = solve_fingering([SymbolicEvent(0, 1, 64, "melody")])
    rendered = render_ascii(result)
    assert "# time(s): 0.000" in rendered
    assert "e|" in rendered
    assert "0" in rendered


def test_event_stream_json_shape_is_documented_by_cli_contract(tmp_path):
    path = tmp_path / "events.json"
    path.write_text(json.dumps({"events": [{"start": 0, "end": 1, "pitch": 64}]}))
    from music_to_tab.io import read_events

    assert read_events(path)[0].pitch == 64
