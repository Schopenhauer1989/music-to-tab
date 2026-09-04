# Claims

## C01: No verified end-to-end open arranger survived the Core Project filter
- **Statement**: No primary-source-reviewed open project in this search provides verified pretrained runnable Full Mix → Fingerstyle Arrangement → Guitar Fingering → Playable TAB inference.
- **Status**: supported
- **Provenance**: ai-suggested
- **Falsification criteria**: A project with obtainable weights, practical local inference, and evidence for all four transformations is found and validated.
- **Proof**: [docs/research/full-mix-to-fingerstyle-tab.md](../../docs/research/full-mix-to-fingerstyle-tab.md)
- **Dependencies**: []
- **Tags**: arrangement, playability, scope

## C02: Stage composition is required for Full Mix input
- **Statement**: The recommended quality path must combine separation, one or more Transcription models, deterministic reduction/fingering, and human review.
- **Status**: supported
- **Provenance**: ai-suggested
- **Falsification criteria**: A validated single model produces acceptable Barely Playable TAB from representative Full Mixes without those explicit stages.
- **Proof**: [docs/research/full-mix-to-fingerstyle-tab.md](../../docs/research/full-mix-to-fingerstyle-tab.md)
- **Dependencies**: [C01]
- **Tags**: pipeline, architecture

## C03: Basic Pitch is a low-friction single-Stem baseline
- **Statement**: Basic Pitch provides practical polyphonic MIDI inference on a single instrument or Stem with a small installation surface, but its TensorFlow 2.15 runtime is not a validated CC 12.0 GPU path in this environment.
- **Status**: supported
- **Provenance**: ai-suggested
- **Falsification criteria**: A reproducible CC 12.0 GPU run or a simpler higher-quality single-Stem baseline supersedes it.
- **Proof**: [docs/research/full-mix-to-fingerstyle-tab.md](../../docs/research/full-mix-to-fingerstyle-tab.md)
- **Dependencies**: []
- **Tags**: basic-pitch, smoke-test, cuda

## C04: 8GB deployment needs explicit memory controls
- **Statement**: Models whose documentation targets 48GB GPUs or ≥12GB VRAM cannot be accepted on the target laptop without batch/chunk controls and a local peak-memory test.
- **Status**: supported
- **Provenance**: ai-suggested
- **Falsification criteria**: A representative smoke test demonstrates safe default operation under 8GB for the selected model.
- **Proof**: [docs/research/full-mix-to-fingerstyle-tab.md](../../docs/research/full-mix-to-fingerstyle-tab.md)
- **Dependencies**: []
- **Tags**: rtx-5060, vram, deployment
