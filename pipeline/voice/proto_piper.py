"""Prototype: Piper ne_NP voices (google medium: 18 speakers, CC-BY-SA-4.0 data; chitwan medium: CC0).
English lines use the same voice (Piper has no matching accent in this set) -> marked as such in the eval."""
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
import wave

sys.stdout.reconfigure(encoding="utf-8")
from piper import PiperVoice, SynthesisConfig  # noqa: E402

BASE = gp("@ws/downloads/voice/piper_ne/ne/ne_NP")
S = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "samples.json"), encoding="utf-8"))
models = {"piper_google": f"{BASE}/google/medium/ne_NP-google-medium.onnx",
          "piper_chitwan": f"{BASE}/chitwan/medium/ne_NP-chitwan-medium.onnx"}
for name, path in models.items():
    out = f"<workspace>/_bmad-output/v6/voice/samples{name}"
    os.makedirs(out, exist_ok=True)
    v = PiperVoice.load(path)
    nspk = v.config.num_speakers
    t0 = time.time()
    tot = 0.0
    for i, s in enumerate(S):
        cfg = SynthesisConfig(speaker_id=(i * 5) % nspk if nspk > 1 else None,
                              length_scale=0.9 if s["emo"] in ("angry", "shout", "fear") else 1.0)
        p = os.path.join(out, s["id"] + ".wav")
        with wave.open(p, "wb") as wf:
            v.synthesize_wav(s["d"] or s["e"], wf, syn_config=cfg)
        with wave.open(p, "rb") as wf:
            tot += wf.getnframes() / wf.getframerate()
    dt = time.time() - t0
    print(f"{name}: speakers {nspk}  {dt:.1f}s for {tot:.1f}s audio  RTF {dt / tot:.3f} (CPU)")
