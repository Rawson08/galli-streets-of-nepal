# Voice bank credits (assets/voice)

All NPC / player / Bishnu Dai speech clips in this folder were synthesised offline on an ordinary PC by
`pipeline/voice/gen_bank.py` from the game's own dialogue bank (`data/dialogue/*.json`).

## Model used for the shipped clips

| Component | Licence | Notes |
|---|---|---|
| **Indic Parler-TTS** (`ai4bharat/indic-parler-tts`, AI4Bharat / IIT Madras + Hugging Face) | **Apache-2.0** (permissive, commercial use OK) | Weights fetched from the byte-identical public mirror `naklitechie/indic-parler-tts` (model.safetensors sha256 `c68daecb60f80c8f…` = official). Speakers used: Amrita (Nepali), Rohit, Aman, Divya, Rani (Hindi), Karan (Dogri), Bikram, Maya (Bodo), Sanjay, Sunita, Nikhil (Marathi), Prakash (Telugu), Bhanu, Champa (Chhattisgarhi — Terai flavour); English tourists via accent descriptions. |
| google/flan-t5-large tokenizer (description prompts) | Apache-2.0 | tokenizer files only |
| Whisper large-v3 (`openai/whisper-large-v3`) | Apache-2.0 | used only for automatic QC (ASR round trip), not shipped |
| Parler-TTS library (huggingface/parler-tts) | Apache-2.0 | generation code |

Citation: *Indic Parler-TTS*, AI4Bharat 2024 (doi:10.57967/hf/5683); Lacombe et al., *Parler-TTS* (2024);
Lyth & King, *Natural language guidance of high-fidelity text-to-speech with synthetic annotations* (arXiv:2402.01912).

No non-commercial (NC) model output is shipped. Evaluated but **not** used: Piper `ne_NP-google-medium`
(18 speakers, data CC-BY-SA-4.0, Piper runtime GPL-3) and `ne_NP-chitwan-medium` (CC0) — slightly worse
intelligibility, no emotion control, no matching English accents.
Not usable / not available: Meta MMS-TTS has no Nepali (npi) checkpoint on the Hub; XTTS-v2 / Kokoro have no Nepali;
F5-TTS is CC-BY-NC; IndicF5 has no Nepali. Community Nepali fine-tunes of Indic Parler carry no licence → skipped.

The voices are synthetic; they do not imitate any real person.
