"""Indic Parler-TTS wrapper (Apache-2.0 model, ai4bharat; weights from the byte-identical mirror
naklitechie/indic-parler-tts, sha256 c68daecb... == official).  Batched GPU generation + post-processing."""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "../..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import os
import sys
import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from voices import VOICES, describe  # noqa: E402

MODEL_DIR = gp("@ws/downloads/voice/indic_parler")


class ParlerTTS:
    def __init__(self, dtype=torch.bfloat16):
        from parler_tts import ParlerTTSForConditionalGeneration
        from transformers import AutoTokenizer
        self.dev = "cuda:0"
        self.model = ParlerTTSForConditionalGeneration.from_pretrained(
            MODEL_DIR, torch_dtype=dtype, low_cpu_mem_usage=True).to(self.dev)
        self.model.eval()
        self.tok = AutoTokenizer.from_pretrained(MODEL_DIR)
        # description tokenizer = google/flan-t5-large's (Apache-2.0), downloaded separately
        self.dtok = AutoTokenizer.from_pretrained(gp("@ws/downloads/voice/flan_t5_tok"))
        self.sr = self.model.config.sampling_rate

    @torch.inference_mode()
    def batch(self, texts, descs, seed=None):
        """texts/descs: lists of equal length -> list of float32 numpy arrays at self.sr"""
        if seed is not None:
            torch.manual_seed(seed)
        d = self.dtok(descs, return_tensors="pt", padding=True).to(self.dev)
        p = self.tok(texts, return_tensors="pt", padding=True).to(self.dev)
        gen = self.model.generate(input_ids=d.input_ids, attention_mask=d.attention_mask,
                                  prompt_input_ids=p.input_ids, prompt_attention_mask=p.attention_mask,
                                  do_sample=True, return_dict_in_generate=True)
        out = []
        aud = gen.sequences.float().cpu().numpy()
        lens = gen.audios_length if hasattr(gen, "audios_length") else [aud.shape[-1]] * len(texts)
        for i in range(len(texts)):
            a = aud[i].reshape(-1)[: int(lens[i])]
            out.append(a.astype(np.float32))
        return out


def postprocess(a, sr, voice_id):
    """Trim silence, apply the voice's pitch/speed post-process, normalise loudness (~-18 LUFS-ish RMS), limit peaks."""
    import librosa
    v = VOICES.get(voice_id, {})
    pp = v.get("pp")
    a = np.nan_to_num(a)
    # trim leading/trailing silence
    yt, _ = librosa.effects.trim(a, top_db=38)
    if yt.size > sr * 0.2:
        a = yt
    if pp:
        sp = float(pp.get("speed", 1.0))
        semi = float(pp.get("semi", 0.0))
        if abs(sp - 1.0) > 1e-3:
            # resampling slows AND lowers pitch (tape-style) -> natural for elders
            a = librosa.resample(a, orig_sr=int(sr * sp), target_sr=sr)
            semi -= 12.0 * np.log2(sp)
        if abs(semi) > 0.05:
            a = librosa.effects.pitch_shift(a, sr=sr, n_steps=semi)
    # pad 60 ms in / 120 ms out
    a = np.concatenate([np.zeros(int(sr * 0.06), np.float32), a.astype(np.float32), np.zeros(int(sr * 0.12), np.float32)])
    rms = float(np.sqrt(np.mean(a ** 2)) + 1e-9)
    a = a * (0.1 / rms)   # ~ -20 dBFS RMS
    pk = float(np.max(np.abs(a)) + 1e-9)
    if pk > 0.95:
        a = np.tanh(a / pk * 1.5) / np.tanh(1.5) * 0.95 if pk > 1.3 else a * (0.95 / pk)
    return a.astype(np.float32)
