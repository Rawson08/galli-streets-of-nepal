"""Prototype: synthesise samples.json with Indic Parler-TTS -> _bmad-output/v6/voice/samples/indic_parler/*.wav"""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "../..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import json
import os
import sys
import time

import soundfile as sf

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tts_parler import ParlerTTS, postprocess  # noqa: E402
from voices import describe  # noqa: E402

OUT = gp("@ws/_bmad-output/v6/voice/samples/indic_parler")
os.makedirs(OUT, exist_ok=True)
S = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "samples.json"), encoding="utf-8"))
t0 = time.time()
tts = ParlerTTS()
print("load s", round(time.time() - t0, 1), flush=True)
texts = [s["d"] or s["e"] for s in S]
descs = [describe(s["voice"], s["emo"]) for s in S]
# warm-up single, then a batch of all 20 to measure throughput
t1 = time.time()
tts.batch(texts[:1], descs[:1], seed=1)
print("warm s", round(time.time() - t1, 1), flush=True)
t1 = time.time()
auds = tts.batch(texts, descs, seed=7)
gen = time.time() - t1
tot = 0.0
for s, a in zip(S, auds):
    a = postprocess(a, tts.sr, s["voice"])
    tot += len(a) / tts.sr
    sf.write(os.path.join(OUT, s["id"] + ".wav"), a, tts.sr)
print(f"batch20 gen {gen:.1f}s for {tot:.1f}s audio  RTF {gen / tot:.3f}", flush=True)
import torch  # noqa: E402
print("vram peak GB", round(torch.cuda.max_memory_allocated() / 1e9, 2))
