# Heuristics

## H01: Keep learned stages and playability stages separate
- **Rationale**: Raw MIDI or per-string emissions do not encode editorial reduction or physical playability; explicit boundaries prevent silent overclaiming.
- **Provenance**: ai-suggested
- **Sensitivity**: high
- **Code ref**: [docs/research/full-mix-to-fingerstyle-tab.md]

## H02: Start with batch one and serial model residency on 8GB
- **Rationale**: The target GPU has 8,151 MiB; serial execution and short chunks leave room for runtime overhead and avoid multiplying RAM/VRAM by parallel jobs.
- **Provenance**: ai-suggested
- **Sensitivity**: high
- **Code ref**: [docs/research/full-mix-to-fingerstyle-tab.md]

## H03: Pin setuptools below 81 for legacy `pkg_resources` consumers
- **Rationale**: The Basic Pitch smoke test showed current `resampy` imports `pkg_resources`, which setuptools 81+ no longer provides.
- **Provenance**: ai-executed
- **Sensitivity**: medium
- **Code ref**: [/tmp/music-to-tab-smoke/basicpitch]
