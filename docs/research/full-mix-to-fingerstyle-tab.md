# Deployable Full-Mix-to-Fingerstyle-TAB Recommendation

**Research date:** 2026-09-04
**Scope:** local WSL2/Docker inference on an NVIDIA RTX 5060 Laptop GPU with 8,151 MiB reported VRAM; no retraining; J-Pop/ACG and instrumental Full Mix recordings.

## Executive recommendation

There is no primary-source evidence for a single open, pretrained, runnable model that reliably performs `Full Mix -> Fingerstyle Arrangement -> Guitar Fingering -> Playable TAB`. The deployable design must therefore compose source separation and Transcription models with deterministic reduction/fingering code and a human review pass. A model that emits notes, or even string/fret emissions, is not by itself a Fingerstyle Arrangement or Playable TAB.

Retain these seven Core Projects (a Core Project has obtainable pretrained weights and practical inference for a material stage):

1. [ZFTurbo/Music-Source-Separation-Training](https://github.com/ZFTurbo/Music-Source-Separation-Training) (MSST) for current high-quality separation families and published checkpoints.
2. [facebookresearch/demucs](https://github.com/facebookresearch/demucs) for a well-documented, reproducible separation baseline and a useful guitar/piano six-source checkpoint.
3. [openmirlab/mt3-infer](https://github.com/openmirlab/mt3-infer) for a single PyTorch inference API over MR-MT3, MT3-PyTorch, and YourMT3 descendants.
4. [spotify/basic-pitch](https://github.com/spotify/basic-pitch) for lightweight single-Stem polyphonic Transcription to MIDI/note events.
5. [openmirlab/sheetsage-infer](https://github.com/openmirlab/sheetsage-infer) for melody+chord lead-sheet transcription and MIDI/LilyPond/PDF export, subject to its non-commercial model/data license and the 12GB Jukebox requirement.
6. [ErenReyhanlioglu/Guitar-Transcription](https://github.com/ErenReyhanlioglu/Guitar-Transcription), with its separately published [weights](https://github.com/ErenReyhanlioglu/Guitar-Transcription-Weights), for the highest-evidence guitar-specific audio-to-string/fret route.
7. [CrispStrobe/CrispASR](https://github.com/CrispStrobe/CrispASR) for a low-friction C++/GGUF runtime exposing separation, Basic Pitch note events, and TabCNN guitar fret emissions in one binary.

The highest-quality route is a branched pipeline: MSST (or Demucs six-source) separates a Full Mix; MT3-Infer/YourMT3 supplies multi-instrument Symbolic Event Streams; Basic Pitch is run on clean selected Stems; Guitar-Transcription is run only on a genuinely isolated guitar Stem; then a deterministic reduction and fingering solver creates the guitar part and a notation library emits MusicXML/MIDI. The lowest-friction route is CrispASR or Demucs plus Basic Pitch followed by `tuttut`/`gtrsnipe`-style deterministic fret mapping, accepting substantial cleanup.

## Evidence and confidence labels

- **documented**: stated in the project’s own source, README, release, model card, or dependency manifest.
- **experimentally observed**: reproduced in this session on the local WSL2 host.
- **inferred**: engineering estimate from model size, architecture, or documented constraints; it is not a hardware benchmark.

No smoke test was run for a Full Mix containing copyrighted J-Pop/ACG material. No claim below treats a paper score as a local result.

## Core-project evidence matrix

| Project | Material stage and I/O | Weights/inference evidence | License and health | RTX 5060 Laptop 8GB assessment |
|---|---|---|---|---|
| **MSST** | Separation; `inference.py` writes separated WAVs. Supports MDX23C, HTDemucs, BS-RoFormer, Mel-Band RoFormer, SCNet, Apollo, BSMamba2 and others. | README documents an inference command; `docs/pretrained_models.md` links configs and checkpoints, including BS-RoFormer vocal SDR 10.87 dB, Mel-Band 10.98 dB, BS PolarFormer 11.00 dB, and single-stem checkpoints. | MIT code. Checkpoint licenses are not uniform and must be audited per weight before redistribution. Active repository (metadata checked 2026-09-04). | **documented:** configs were tuned for an A6000 48GB and users must reduce batch/accumulation. **inferred:** inference with chunking and batch 1 should fit 8GB; verify peak VRAM for the selected checkpoint. |
| **Demucs v4** | Full Mix → 4 stems (`drums`, `bass`, `other`, `vocals`) or `htdemucs_6s` adding `guitar` and `piano`; WAV/MP3 output. | Official README documents PyPI install, pretrained model names, model download on first use, CLI/API, and 9.00/9.20 dB SDR claims on MUSDB-HQ. | MIT source; repository archived/read-only since 2025-01-01 and explicitly says it is no longer maintained. Weight terms must be checked separately. | **documented:** at least 3GB GPU RAM; about 7GB with default arguments; `--segment` reduces memory and HT models have a 7.8s maximum segment. **inferred:** the 8GB card is viable with segmenting, but not with arbitrary parallel jobs. |
| **MT3-Infer** | Multi-instrument Transcription; `transcribe()`/CLI produce MIDI. MR-MT3, MT3-PyTorch, YourMT3 backends. | README documents PyPI install, automatic checkpoint download, explicit model loading, diagnostics, and checkpoint sizes (~176MB, ~176MB, ~536MB). It states that MR-MT3 is SHA256-verified; the other two are not enforced at download time. | Wrapper MIT. Vendored upstream licensing is mixed: MR-MT3 is stated MIT; MT3-PyTorch upstream has no declared license; YourMT3 provenance must be reviewed against its [GPL-3.0 source repository](https://github.com/mimbres/YourMT3). Do not ship the unlicensed backend without legal review. | **documented:** benchmarked by the project on RTX 4090 with PyTorch/CUDA 12.6. **inferred:** model weights are small enough for 8GB, but decoder activation and audio length still require a batch-1/chunk policy. No local MT3 inference was completed. |
| **Basic Pitch** | Single-instrument or selected-Stem polyphonic Transcription; MIDI with pitch bends, raw outputs, and note-event CSV. | Spotify README documents `pip install basic-pitch`, Python 3.7–3.11, TensorFlow/CoreML/TFLite/ONNX serializations, CLI, and `predict()` API. The model is explicitly instrument-agnostic/polyphonic and works best one instrument at a time. | Apache-2.0 repository/model runtime. Active upstream with releases/issues. | **experimentally observed:** CPython 3.11 install and official `vocadito_10.wav` generated MIDI in 16.69s CPU, after pinning `setuptools<81` because current `resampy` imports `pkg_resources`; max RSS was ~860,500 KB. **experimentally observed:** TensorFlow 2.15 identified the RTX 5060 (CC 12.0) but warned that no compatible CUDA kernels were bundled and began a potentially 30-minute PTX JIT; that run was stopped. Use ONNX/TFLite or CPU until a CC 12-compatible runtime is validated. |
| **SheetSage-Infer** | Audio → lead sheet (melody + chord symbols); exports MIDI, LilyPond, and PDF. It is not a guitar arranger or TAB generator. | README documents PyPI install, runtime checkpoint manifests, CPU handcrafted-feature and GPU Jukebox paths, and runtime download of trained checkpoints. | MIT code; SheetSage checkpoints and HookTheory-derived data are CC BY-NC-SA 3.0 and are never bundled. The original project is not affiliated with this maintenance fork. | **documented:** Jukebox feature path requires ≥12GB VRAM and 60–600s audio; CPU handcrafted path has no 12GB requirement. **decision:** exclude Jukebox path on this 8GB machine; keep CPU path as a chord/melody scaffold only. |
| **Guitar-Transcription + weights** | Guitar-specific audio → six-string, 21-state (0–19 + silence) string/fret TAB predictions; auxiliary pitch/string/hand-position heads. | Main README documents the architecture, six-fold GuitarSet results (TAB F1 0.783, TDR 0.946), setup, and inference/evaluation. The weights repository publishes six fold `model_best.pt` files and reports mean held-out F1 0.784/TDR 0.946. | MIT code and weights repositories; trained on GuitarSet (CC BY-4.0). The paper is currently under review. | **documented:** CUDA 12.6 PyTorch index and separate Python 3.11/3.12 environments; paper runs used an A100. **inferred:** inference should fit 8GB because the network is a small CNN/MLP, but the repo does not publish a 5060 peak-VRAM measurement. It requires feature extraction and is not an arbitrary Full Mix model. |
| **CrispASR** | C++/GGUF runtime; `--separate` produces stems, `--backend basic-pitch` emits note events, and `--tab` emits per-frame per-string fret scores. | README and v0.8.18 release document auto-downloadable GGUF assets, CLI/API, TabCNN end-to-end comparison against EGSet12 (TAB F1 0.7732 vs 0.7708 Torch reference), and explicit warning that `--tab` emits emissions rather than a constrained playable TAB. | MIT code; TabCNN weights are CC BY 4.0 (EGSet12) and must carry attribution. Active releases and CUDA/CPU binaries. | **documented:** CUDA builds, quantization, and unified-memory fallback are supported. **inferred:** GGUF/quantized TabCNN and Basic Pitch assets should fit easily in 8GB; no local CrispASR binary smoke test was run. |

### Why other attractive candidates are not additional Core Projects

- `mimbres/YourMT3` is a real pretrained multi-track AMT project with a public demo, but its own repository is GPL-3.0 and its README is a minimal pre-release pointer. Treat it as an MT3-Infer backend with an explicit license gate, not as an independently packaged recommendation.
- The original `magenta/mt3` is valuable primary research, but its JAX/Flax/t5x stack and current installation issues make it a poor local Core Project. MT3-Infer exists specifically to isolate the runnable PyTorch descendants.
- `simon-minami/tabcnn` describes training/evaluation and requires GuitarSet; it does not publish a turnkey pretrained inference path. The newer Guitar-Transcription and CrispASR artifacts have stronger weight/inference evidence.
- `SynthTab` provides useful baselines and a large synthesized dataset, but the official repository says the dataset is CC BY-NC 4.0 and documents rendering bugs; it is a training/data resource, not a frictionless inference product.

## Arrangement, fingering, and output boundary

No retained Core Project performs the complete musical reduction needed for Fingerstyle Arrangement. The practical boundary is:

1. **Transcription:** infer time/pitch/instrument events from Full Mix or Stems.
2. **Musical reduction (glue code):** select melody, bass, chord-defining tones, and rhythm; remove vocals/drums when undesired; resolve duplicate notes; quantize only after preserving expressive timing.
3. **Fingerstyle Arrangement (glue + review):** choose which selected events a single guitarist should perform simultaneously, revoice chords, and deliberately simplify dense passages.
4. **Guitar Fingering:** map each retained pitch to a string/fret/tuning/position while enforcing string exclusivity, fret range, hand-span and movement costs.
5. **Playable TAB:** validate timing, collisions, stretches, open-string choices, capo/tuning, and articulations; render and audition before calling the result Playable TAB.

Credible deterministic substitutes:

- [tuttut](https://github.com/natecdr/tuttut) is MIT, installs with pip, maps MIDI to guitar tabs with a configurable tuning, and states that it works best on single-channel/single-instrument MIDI. It warns that complicated MIDI and advanced techniques (slides, hammer-ons, pull-offs) need manual work. Use it for quick fingering, not as a learned arranger.
- [gtrsnipe](https://github.com/scottvr/gtrsnipe) documents MIDI/audio input, a customizable fretboard mapper, ASCII TAB output, optional Demucs/Basic Pitch stages, movement/fret-span penalties, and an explicit “fledgling” audio-to-tab pipeline. Its repository license is not machine-detectable (`NOASSERTION`), so review before redistribution.
- [music21](https://github.com/cuthbertLab/music21) is BSD-3-Clause and officially documents reading/writing MIDI and MusicXML. Use it or [partitura](https://github.com/CPJKU/partitura) (MIT; imports MusicXML/Kern/MIDI/MEI and saves MIDI/MusicXML) for symbolic reduction, validation, and interchange.
- [alphaTab](https://github.com/CoderLine/alphaTab) is a notation/TAB rendering SDK that imports Guitar Pro 3–8, MusicXML, and alphaTex; its docs also document Guitar Pro 7 and alphaTex exporters. It is a renderer/importer, not a Transcription or arrangement model.

These tools are intentionally not counted as Core Projects because they do not provide pretrained weights for a material learned stage.

## Recommended pipelines

### Highest-quality (more setup, best chance of useful ACG output)

1. Decode/normalise the Full Mix to 44.1kHz WAV and keep the source immutable.
2. Run MSST with a documented six-stem or instrument-appropriate checkpoint. If the chosen MSST weight has unclear terms or fails its smoke test, fall back to Demucs `htdemucs_6s` with a segment that leaves VRAM headroom.
3. Run MT3-Infer/YourMT3 on the Full Mix and the separated Stems to obtain instrument-labelled candidate events. Run Basic Pitch on the clean guitar, piano, or other melodic Stems where per-instrument accuracy matters more than global context.
4. If a guitar Stem is present, run Guitar-Transcription fold models and compare its string/fret candidates with the pitch events. Use CrispASR TabCNN emissions as a small independent cross-check, not as a final argmax TAB.
5. Use SheetSage CPU mode only for a melody/chord scaffold when its CC BY-NC-SA terms are acceptable; do not use its 12GB Jukebox path on the target GPU.
6. Apply an explicit reduction policy: retain the lead melody, bass at phrase boundaries, chord tones that define harmony, and a bounded rhythmic pulse; discard or simplify conflicting notes rather than passing all notes to a fret mapper.
7. Solve Guitar Fingering with constrained dynamic programming (tuning, six-string exclusivity, fret range, ≤4-fret default hand span, movement/string-switch penalties, optional capo). Render MusicXML and MIDI; import into alphaTab or a score editor, then manually correct articulations and dense measures.

This route is evidence-backed at each learned stage but still requires human decisions at reduction and final playability. It is the recommended research/quality path, not an automated guarantee.

### Lowest-friction (fastest path to Barely Playable TAB)

1. Use a CrispASR CUDA binary with `--separate` and a guitar/other stem where available; otherwise use Demucs `htdemucs`/`htdemucs_6s` with a memory-safe segment.
2. Run CrispASR `--backend basic-pitch` or the Basic Pitch CLI on the selected Stem.
3. Feed the resulting single-instrument MIDI to `tuttut` or the fretboard mapper in `gtrsnipe`, with standard tuning, a conservative fret span, and a visible “needs review” marker for discarded/out-of-range notes.
4. Export ASCII TAB immediately; optionally convert the same cleaned event list through music21/partitura to MusicXML/MIDI. Use alphaTab only for rendering/import, not as an arranger.

The direct CrispASR `--tab` path is even shorter for a clean solo-guitar recording, but its own docs say the output is unconstrained per-string emissions; a Viterbi/DP caller is mandatory before calling the result Playable TAB. Mixed Full Mix audio is out of domain for TabCNN, so separation remains necessary.

### Stage-by-stage alternatives

| Stage | Preferred | Alternatives and trade-offs |
|---|---|---|
| Full Mix → Stems | MSST BS/Mel-Band RoFormer or a documented six-stem checkpoint | Demucs `htdemucs_6s` (simpler, archived, ~7GB documented default); CrispASR `--separate` (lowest friction, model-specific coverage) |
| Full Mix/Stem → multi-instrument Transcription | MT3-Infer MR-MT3/YourMT3 (license-gated) | Original Magenta MT3 (JAX stack, high friction); Basic Pitch per Stem (easy, one instrument at a time); SheetSage for melody+chords only |
| Guitar-specific Transcription | Guitar-Transcription weights on an isolated guitar Stem | CrispASR TabCNN emissions (tiny/fast; no decoder); Basic Pitch + downstream guitar filtering (less string information) |
| Melody/chord scaffold | SheetSage CPU path where non-commercial terms are acceptable | MT3-Infer event/chord post-processing; deterministic chord estimation from MIDI (must be validated) |
| Fingerstyle Arrangement | Custom reduction policy + human review | music21/partitura transformations; no verified pretrained arranger survived the Core Project filter |
| Guitar Fingering | Constrained DP/Viterbi over fret/string candidates; `tuttut` for a quick baseline | `gtrsnipe` mapper (feature-rich but `NOASSERTION` repo license); manual score-editor fingering |
| MIDI | Basic Pitch, MT3-Infer, music21, partitura | pretty_midi/mido are serialization helpers, not arrangement engines |
| MusicXML | music21 or partitura | SheetSage exports LilyPond/PDF/MIDI, not guitar TAB MusicXML directly; add a conversion layer |
| Guitar Pro/TAB display | alphaTab import/render; a score editor for final authoring | ASCII TAB from tuttut/gtrsnipe; do not promise lossless Guitar Pro export from generic MIDI |

## RTX 5060 Laptop 8GB deployment plan

The host check in this session reported `NVIDIA GeForce RTX 5060 Laptop GPU, 8151 MiB, driver 581.15, compute capability 12.0` under WSL2. This is **experimentally observed**, not a claim that every CUDA/PyTorch build supports CC 12.0.

- Pin one environment per framework family: a PyTorch/CUDA environment for MSST, Demucs, MT3-Infer, and Guitar-Transcription; a TensorFlow/ONNX/TFLite environment for Basic Pitch; and a binary/container for CrispASR. Do not install all dependency trees into one Python environment.
- Start with batch 1, one model resident, short overlap/chunk windows, and no parallel tracks. Record peak allocated and reserved VRAM for each selected checkpoint.
- Demucs has the clearest target: default documented GPU use is about 7GB, so reserve headroom by setting `--segment` (HT models max 7.8s), disabling shifts, and processing Stems serially.
- MSST’s own A6000 warning means 8GB compatibility is not documented. Treat a model as accepted only after a local inference smoke test with peak VRAM below 7.5GB and no OOM.
- MT3-Infer’s published RTX 4090 timing is useful for relative speed, not compatibility proof. Test 30–60s excerpts first and cap decoder length.
- SheetSage Jukebox is explicitly incompatible with 8GB; use CPU handcrafted features or omit it.
- Basic Pitch’s local TensorFlow experiment proves device discovery but also proves a runtime gap for CC 12.0. Prefer an ONNX/TFLite runtime with a tested CUDA provider, or use its successful CPU path.
- GGUF quantisation and CrispASR’s unified-memory fallback are attractive for the low-friction path, but still measure latency and RAM spill on the actual laptop.

## Smoke-test record

| Test | Result | Confidence |
|---|---|---|
| Host | WSL2 Linux kernel 6.6.87.2; RTX 5060 Laptop, 8151 MiB, driver 581.15, CC 12.0 | experimentally observed |
| Basic Pitch install | Isolated CPython 3.11 environment; `basic-pitch==0.4.0`; initial install failed because `resampy` imported missing `pkg_resources` from setuptools 84; `setuptools==80.10.2` fixed the environment | experimentally observed |
| Basic Pitch CPU inference | Official `tests/resources/vocadito_10.wav` (SHA256 `0978bde1c130ae26a9cfcd90012f12fdaf9877bbe45cf21c5237ba7ac9b8703b`) → `vocadito_10_basic_pitch.mid`; exit 0, 16.69s wall, max RSS ~860.5MB | experimentally observed |
| Basic Pitch GPU attempt | TensorFlow 2.15 created a CUDA device with 5144MB visible but warned no CC 12.0 kernels and began long PTX JIT; process stopped before a completed GPU output | experimentally observed; not a successful GPU smoke test |
| Demucs/MSST/MT3-Infer/SheetSage/Guitar-Transcription/CrispASR | Not locally run in this session; no representative ACG audio was provided and several environments/checkpoints are large | not tested |

## Benchmark and acceptance rubric

The issue’s benchmark set is intentionally not fixed yet. Once candidate input/output constraints are known, freeze six 30–90s excerpts: two vocal J-Pop/ACG Full Mixes, two dense instrumentals, one guitar solo, and one clean single-guitar recording. Obtain redistribution permission or use public-domain/CC recordings. Keep one held-out song out of threshold tuning.

Score each candidate/pipeline on:

- separation SDR/SI-SDR and audible leakage where references exist;
- note onset F1 (50ms tolerance), pitch accuracy, offset/rhythm error, and instrument confusion;
- string/fret accuracy for guitar references (TAB F1 and TDR where available);
- percentage of notes surviving guitar constraints, maximum fret span, collision count, and out-of-range drops;
- MusicXML/MIDI parse-and-render validity;
- cold-start time, steady-state realtime factor, peak VRAM/RAM, and manual cleanup minutes;
- a human “Barely Playable TAB” gate: melody recognisable, timing usable, no obvious impossible spans after bounded cleanup.

Do not combine metrics across Transcription, Fingerstyle Arrangement, and Guitar Fingering into one “accuracy” number. Report learned output, glue heuristics, and human edits separately.

## Irreducible gaps and operating policy

- Dense ACG mixes contain vocals, synths, doubled guitars, and effects that are not represented by GuitarSet or MUSDB labels; expect leakage and missing notes.
- A multi-instrument Transcription can be musically correct yet unusable as a single-guitar part. Reduction is an editorial task, not a neutral format conversion.
- String/fret position is not uniquely identifiable from ordinary mono guitar audio; even high TDR on GuitarSet does not establish correctness on arbitrary recordings.
- Chords, bends, slides, hammer-ons/pull-offs, palm mute, let-ring, and expressive timing need explicit event policies and manual review.
- Model/code licenses and checkpoint/data licenses differ. Keep an asset manifest with source URL, revision, SHA256, license, and whether commercial redistribution is allowed.
- “Barely Playable” is an early acceptance threshold. The final deliverable must preserve uncertainty and a review queue rather than silently dropping hard notes.

## Primary-source index

- [Demucs README, model list, GPU memory, API, and archive notice](https://github.com/facebookresearch/demucs/blob/main/README.md)
- [MSST README](https://github.com/ZFTurbo/Music-Source-Separation-Training) and [pretrained model table](https://github.com/ZFTurbo/Music-Source-Separation-Training/blob/main/docs/pretrained_models.md)
- [Basic Pitch README](https://github.com/spotify/basic-pitch/blob/main/README.md) and [license](https://github.com/spotify/basic-pitch/blob/main/LICENSE)
- [MT3-Infer README](https://github.com/openmirlab/mt3-infer) and [checkpoint registry](https://github.com/openmirlab/mt3-infer/blob/master/mt3_infer/config/checkpoints.yaml)
- [YourMT3 source and GPL-3.0 license](https://github.com/mimbres/YourMT3)
- [SheetSage-Infer README](https://github.com/openmirlab/sheetsage-infer) and [license layering notice](https://github.com/openmirlab/sheetsage-infer/blob/master/NOTICE)
- [Guitar-Transcription README](https://github.com/ErenReyhanlioglu/Guitar-Transcription) and [published weights/results](https://github.com/ErenReyhanlioglu/Guitar-Transcription-Weights)
- [CrispASR README](https://github.com/CrispStrobe/CrispASR) and [TabCNN release notes](https://github.com/CrispStrobe/CrispASR/releases)
- [tuttut README](https://github.com/natecdr/tuttut)
- [gtrsnipe README](https://github.com/scottvr/gtrsnipe)
- [music21 MIDI documentation](https://music21.org/music21docs/moduleReference/moduleMidiBase.html) and [BSD-3-Clause license](https://github.com/cuthbertLab/music21/blob/master/LICENSE)
- [partitura README](https://github.com/CPJKU/partitura)
- [alphaTab format/import/export documentation](https://docs.alphatab.net/docs/introduction) and [exporter guide](https://docs.alphatab.net/docs/guides/exporter)
