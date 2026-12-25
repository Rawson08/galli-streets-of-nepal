# pipeline/: upstream data and asset tools

These tools run **before** [`Tools/`](../Tools/). They fetch open data and build the [`map_data/`](../map_data/) package. They also cover the Nepal-wide atlas and the research tools for voice, people and assets. You don't need them to build the current game: the data pack already contains their outputs.

| Folder | What it does | Status |
|---|---|---|
| [`butwal/`](butwal/) | Fetch OSM (Overpass) and free DEMs over Butwal, then build and validate the `map_data/` package | **core**; used to (re)build map_data |
| [`atlas/`](atlas/) | Variable-scale Nepal atlas: sites at 1:1, cities ~0.1, countryside compressed, plus the real Kathmandu-Butwal corridors | research; the next milestone |
| [`voice/`](voice/) | Nepali/English dialogue voice bank with Indic Parler-TTS, checked with a Whisper round trip | research |
| [`humans/`](humans/) | MakeHuman/MPFB body generator in headless Blender (CC0 base meshes) | research |
| [`sketchfab/`](sketchfab/) | Licence-safe Sketchfab search, staging, provenance audit and quarantine | used to pick the CC BY assets |
| [`legacy_godot/`](legacy_godot/) | Scripts from the earlier Godot prototype, kept for reference | legacy |
| [`glm.py`](glm.py) | Tiny client for any OpenAI-compatible LLM, used to draft bulk text such as generic shop names | optional; needs `secrets/llm_config.json` |

Python setup: `pip install -r requirements.txt` at the repo root. `atlas/` also needs `pip install -r pipeline/atlas/requirements-lock.txt` (osmium). `voice/` needs PyTorch and transformers (see its README).

Downloads and intermediate outputs go to `pipeline/<tool>/dl`, `pipeline/<tool>/out` (git-ignored) or to `GALLI_WORKSPACE` (default `../galli_workspace`). Downloaded files are always treated as untrusted data: they are parsed, never executed.
