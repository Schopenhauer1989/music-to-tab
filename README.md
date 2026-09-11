# Music-to-Tab

This repository implements the deterministic boundary of a staged Full Mix-to-Playable TAB workflow.

The learned stages remain replaceable:

```text
Full Mix
  -> Audio Separator / Demucs / MSST
  -> MT3-Infer / Omnizart / Basic Pitch
  -> Symbolic Event Stream JSON
  -> Arrangement Engine (this repository)
  -> constrained Guitar Fingering (this repository)
  -> ASCII TAB + review findings
```

The current core intentionally accepts a normalized Symbolic Event Stream instead of downloading model weights. This makes reduction and playability testable independently of GPU/framework compatibility.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
pytest
```

Input is JSON containing events in seconds and MIDI pitches:

```json
{
  "events": [
    {"start": 0.0, "end": 0.5, "pitch": 64, "role": "melody", "source": "vocal"},
    {"start": 0.0, "end": 0.5, "pitch": 40, "role": "bass", "source": "bass"}
  ]
}
```

Generate a reviewable TAB:

```bash
music-to-tab tab events.json output.tab
music-to-tab arrange events.json output.json
music-to-tab validate events.json
```

`arrange` keeps dropped events and unresolved notes in JSON. The CLI exits with status `2` when the result is not yet Barely Playable TAB; it never silently calls an unresolved output finished TAB.

## Scope and next adapters

The external recommendations are runtime adapters, not hard-coded package dependencies. The next integration should normalize:

- Audio Separator/MSST/Demucs stem outputs;
- MT3-Infer and Omnizart transcription outputs;
- Basic Pitch as a low-friction single-Stem fallback.

Before accepting a backend on the target RTX 5060 Laptop 8GB, record its exact revision, model checksum/license, peak VRAM/RAM, and a representative smoke-test output. A model transcription is not a Fingerstyle Arrangement, and a raw string/fret prediction is not Playable TAB.
