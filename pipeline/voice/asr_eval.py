"""ASR round-trip intelligibility check with Whisper large-v3 (Apache-2.0).
usage: python -I asr_eval.py <samples.json> <dir1> [dir2 ...]
For every <dir>/<id>.wav transcribes (lang ne, or en for English lines) and reports CER vs the reference,
plus listen-proxy stats (duration, chars/sec, peak, RMS dBFS, clipped fraction). Writes <dir>/eval.json."""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "../..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import json
import os
import re
import sys
import unicodedata

import numpy as np
import soundfile as sf
import torch

sys.stdout.reconfigure(encoding="utf-8")
WHISPER = gp("@ws/downloads/voice/whisper_v3")


def norm(s):
    s = unicodedata.normalize("NFC", s.lower())
    s = re.sub(r"[\u0964\u0965.,!?;:'\"()\-–—…|/]", " ", s)
    s = s.replace("\u200d", "").replace("\u200c", "")
    return re.sub(r"\s+", " ", s).strip()


def cer(ref, hyp):
    r, h = norm(ref).replace(" ", ""), norm(hyp).replace(" ", "")
    if not r:
        return 0.0
    d = list(range(len(h) + 1))
    for i in range(1, len(r) + 1):
        prev, d[0] = d[0], i
        for j in range(1, len(h) + 1):
            cur = d[j]
            d[j] = min(d[j] + 1, d[j - 1] + 1, prev + (r[i - 1] != h[j - 1]))
            prev = cur
    return d[len(h)] / len(r)


def main():
    from transformers import WhisperForConditionalGeneration, WhisperProcessor
    samples = json.load(open(sys.argv[1], encoding="utf-8"))
    proc = WhisperProcessor.from_pretrained(WHISPER)
    model = WhisperForConditionalGeneration.from_pretrained(WHISPER, torch_dtype=torch.float16, low_cpu_mem_usage=True).to("cuda").eval()
    for d in sys.argv[2:]:
        res = []
        for s in samples:
            p = os.path.join(d, s["id"] + ".wav")
            if not os.path.exists(p):
                continue
            a, sr = sf.read(p, dtype="float32")
            if a.ndim > 1:
                a = a.mean(1)
            import librosa
            a16 = librosa.resample(a, orig_sr=sr, target_sr=16000) if sr != 16000 else a
            en = not s.get("d")
            ref = s["e"] if en else s["d"]
            feats = proc(a16, sampling_rate=16000, return_tensors="pt").input_features.to("cuda", torch.float16)
            with torch.inference_mode():
                ids = model.generate(feats, language="en" if en else "ne", task="transcribe", max_new_tokens=200)
            hyp = proc.batch_decode(ids, skip_special_tokens=True)[0]
            dur = len(a) / sr
            pk = float(np.max(np.abs(a)))
            rms = 20 * np.log10(float(np.sqrt(np.mean(a ** 2))) + 1e-9)
            clip = float(np.mean(np.abs(a) > 0.99))
            r = {"id": s["id"], "cer": round(cer(ref, hyp), 3), "dur": round(dur, 2), "cps": round(len(norm(ref)) / max(dur, 0.1), 1),
                 "peak": round(pk, 3), "rms_db": round(rms, 1), "clip": round(clip, 4), "hyp": hyp, "ref": ref}
            res.append(r)
            print(f"{d.split('/')[-1]:>10} {s['id']:<18} CER {r['cer']:.2f} dur {dur:5.2f} cps {r['cps']:5.1f} pk {pk:.2f} rms {rms:5.1f} | {hyp[:60]}", flush=True)
        if res:
            m = float(np.mean([r["cer"] for r in res]))
            mne = [r["cer"] for r in res if not r["id"].startswith(("10_", "11_"))]
            print(f"== {d}: mean CER {m:.3f}  (Nepali only {np.mean(mne) if mne else 0:.3f}) n={len(res)}")
            json.dump({"mean_cer": m, "mean_cer_ne": float(np.mean(mne)) if mne else None, "items": res},
                      open(os.path.join(d, "eval.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
