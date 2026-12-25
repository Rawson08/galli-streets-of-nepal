# pipeline/voice/: dialogue voice bank (research)

Generates Nepali and English voice lines for the dialogue bank with **Indic Parler-TTS** (AI4Bharat, Apache-2.0). Every clip is checked with a **Whisper large-v3** speech-recognition round trip (Apache-2.0).

| Script | Purpose |
|---|---|
| `dl.py` | Download a model into `<workspace>/downloads/voice/<name>` (Hugging Face; set `HF_TOKEN` for gated repos) |
| `voices.py` | Voice catalogue: speakers, descriptions, pitch and speed post-processing for variety |
| `tts_parler.py` | Batched GPU synthesis wrapper |
| `gen_bank.py` | Voice the whole bank; resumable and cached by text hash; `--manifest` writes the index |
| `asr_eval.py` | Intelligibility check (CER) plus loudness and duration stats |
| `proto_parler.py`, `proto_piper.py`, `samples.json` | Prototypes and sample lines (Piper ne_NP voices for comparison) |
| `sync_bank.py` | Copy a generated bank into a game copy |

Needs a CUDA GPU, `torch`, `transformers`, `soundfile` and `numpy`. Model licences are in [CREDITS.md](CREDITS.md). The dialogue text itself is not in this repo yet.
