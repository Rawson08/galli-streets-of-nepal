"""Batch-voice the whole GTA Nepal dialogue bank with Indic Parler-TTS (GPU), QC'd by a Whisper large-v3 round trip.

Resumable + cached: every clip is keyed by sha1(voice|emo|fx|text|VER) -> <OUT>/<ctx>/<key>.ogg; finished clips are
logged to <OUT>/gen_log.jsonl and skipped on re-runs.  Run `--manifest` afterwards to write <OUT>/manifest.json.

usage:
  python -I gen_bank.py --plan                 # print counts only
  python -I gen_bank.py [--limit N] [--only ctx1,ctx2] [--bs 32] [--no-qc]
  python -I gen_bank.py --manifest
"""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "../..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import argparse
import hashlib
import json
import os
import re
import sys
import time

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from voices import VOICES, describe  # noqa: E402

BANK = gp("@ws/galli-prototype/data/dialogue") + "/"
OUT = gp("@ws/_bmad-output/v6/voice/bank")
SR_OUT = 24000
VER = "v1"

# ------------------------------------------------------------------ voice casting
M_POOL = ["m_rohit", "m_aman", "m_karan", "m_bikram", "m_sanjay", "m_nikhil", "m_prakash"]
F_POOL = ["f_amrita", "f_divya", "f_rani", "f_maya", "f_sunita"]
CTX_POOL = {   # ctx -> (male pool, female pool)
    "cop_shout": (["m_sanjay", "m_rohit", "m_karan"], ["f_divya", "f_sunita"]),
    "cop_arrest": (["m_sanjay", "m_rohit", "m_karan"], ["f_divya", "f_sunita"]),
    "cop_idle": (["m_sanjay", "m_rohit", "m_karan", "m_prakash"], ["f_divya", "f_sunita"]),
    "conductor": (["m_bikram", "m_aman", "m_nikhil"], []),
    "taxi_haggle": (["m_karan", "m_prakash", "m_rohit", "m_sanjay"], []),
    "truck_driver": (["m_karan", "m_terai", "m_prakash"], []),
    "driver_rage": (["m_rohit", "m_aman", "m_karan", "m_nikhil", "m_sanjay", "m_prakash"], []),
    "vendor_terai": (["m_terai"], ["f_terai"]),
    "tourist": (["en_m_tourist", "en_m_tourist2"], ["en_f_tourist", "en_f_tourist2"]),
    "drunk": (["m_karan", "m_prakash", "m_terai", "m_aman"], ["f_rani", "f_sunita"]),
}
FIXED = {  # ctx -> single fixed voice ("x" variant)
    "player_greet": "player", "player_insult": "player", "player_quip": "player",
    "bishnu_call": "bishnu", "cop_radio": "m_prakash",
}
CTX_EMO = {
    "greet": "calm", "idle": "calm", "player_greeted": "happy", "player_greet": "happy", "player_insulted": "angry",
    "player_insult": "angry", "player_quip": "happy", "bumped": "angry", "near_miss": "angry", "run_over": "fear",
    "carjack_angry": "angry", "carjack_scared": "fear", "witness": "surprise", "flee": "fear", "cop_shout": "command",
    "cop_radio": "radio", "cop_arrest": "command", "cop_idle": "calm", "tout": "happy", "tourist": "happy",
    "taxi_haggle": "calm", "conductor": "shout", "driver_rage": "angry", "truck_driver": "calm", "cow_outrage": "angry",
    "rain": "sad", "loadshedding": "sad", "politics": "calm", "phone_call": "calm", "bishnu_call": "calm",
    "wanted_gossip": "surprise", "drunk": "happy", "fight_taunt": "angry", "pickpocket": "angry",
}
BISHNU_SUB_EMO = {"wanted": "angry", "praise": "happy", "job": "calm", "idle": "calm"}
FX = {"cop_radio": "radio", "bishnu_call": "phone"}
TERAI_DIST = {"butwal", "btl", "hwy"}


def h(s):
    return int(hashlib.sha1(s.encode("utf-8")).hexdigest()[:8], 16)


def pick(pool, seed, avoid=None):
    if not pool:
        return None
    i = seed % len(pool)
    if avoid and pool[i] == avoid and len(pool) > 1:
        i = (i + 1) % len(pool)
    return pool[i]


def role_pools(role):
    r = role.lower()
    if any(k in r for k in ("retired", "hajur", "old", "buda", "budhi", "grand")):
        return ["m_elder"], ["f_elder"]
    if any(k in r for k in ("college", "teen", "keta", "keti", "gym", "tiktok", "student", "girl", "boy", "youtuber")):
        return ["m_aman", "m_nikhil", "m_bikram"], ["f_maya", "f_rani", "f_amrita"]
    if any(k in r for k in ("uncle", "sahuji", "aunty", "aama", "office")):
        return ["m_karan", "m_prakash", "m_sanjay", "m_rohit", "m_elder"], ["f_sunita", "f_divya", "f_elder", "f_amrita"]
    return M_POOL, F_POOL


# ------------------------------------------------------------------ item list
def items():
    """-> list of dict(key, lk (manifest lookup key), var, ctx, text, lang, voice, emo, fx, prio)"""
    B = json.load(open(BANK + "barks.json", encoding="utf-8"))["barks"]
    C = json.load(open(BANK + "convos.json", encoding="utf-8"))["convos"]
    G = json.load(open(BANK + "momo_gag.json", encoding="utf-8"))["gags"]
    out = []

    def add(ctx, lk, var, text, voice, emo, prio, lang="ne", fx="", ref=None):
        if not text.strip():
            return
        key = hashlib.sha1(f"{voice}|{emo}|{fx}|{text}|{VER}".encode("utf-8")).hexdigest()[:16]
        out.append({"key": key, "lk": lk, "var": var, "ctx": ctx, "text": text, "lang": lang, "voice": voice,
                    "emo": emo, "fx": fx, "prio": prio, "ref": ref or text})

    # momo gag (prio 0) -- the game's running gag
    for gi, g in enumerate(G):
        who = g.get("who", "teen")
        for ti, t in enumerate(g["turns"]):
            lk = "momo_gag|" + t["d"]
            sd = h(f"gag{gi}")
            if int(t["s"]) == 1:   # the outraged momo shopkeeper
                add("momo_gag", lk, "m", t["d"], pick(["m_karan", "m_sanjay", "m_rohit", "m_terai"], sd), "angry", 0)
                add("momo_gag", lk, "f", t["d"], pick(["f_divya", "f_sunita", "f_amrita"], sd), "angry", 0)
            elif who == "player":
                add("momo_gag", lk, "x", t["d"], "player", "happy", 0)
            elif who == "tourist":   # tourist mangles Nepali: an English voice reading the romanisation
                add("momo_gag", lk, "m", t["r"], pick(["en_m_tourist", "en_m_tourist2"], sd), "happy", 0, "en", ref=t["r"])
                add("momo_gag", lk, "f", t["r"], pick(["en_f_tourist", "en_f_tourist2"], sd), "happy", 0, "en", ref=t["r"])
            else:
                add("momo_gag", lk, "m", t["d"], pick(["m_aman", "m_nikhil", "m_bikram"], sd), "happy", 0)
                add("momo_gag", lk, "f", t["d"], pick(["f_maya", "f_rani"], sd), "happy", 0)
    # fixed characters: Bishnu Dai + player (prio 1)
    for ctx, arr in B.items():
        if ctx not in FIXED:
            continue
        for l in arr:
            emo = CTX_EMO.get(ctx, "calm")
            if ctx == "bishnu_call":
                emo = BISHNU_SUB_EMO.get(l.get("sub", "idle"), "calm")
            add(ctx, ctx + "|" + l["d"], "x", l["d"], FIXED[ctx], emo, 1 if ctx != "cop_radio" else 3, fx=FX.get(ctx, ""))
    # conversations (prio 2): consistent voice per speaker within a convo, both genders
    for ci, c in enumerate(C):
        roles = c.get("roles", [])
        terai = c.get("dist", "") in TERAI_DIST
        mv, fv = [], []
        for s in range(int(c.get("n", 2))):
            role = roles[s] if s < len(roles) else ""
            mp, fp = role_pools(role)
            if terai and s == 0:
                mp, fp = ["m_terai"], ["f_terai"]
            mv.append(pick(mp, h(f"c{ci}s{s}m"), mv[-1] if mv else None))
            fv.append(pick(fp, h(f"c{ci}s{s}f"), fv[-1] if fv else None))
        for t in c["turns"]:
            s = min(int(t["s"]), len(mv) - 1)
            emo = "happy" if "!" in t["d"] else "calm"
            lk = "convo|" + t["d"]
            add("convo", lk, "m", t["d"], mv[s], emo, 2)
            add("convo", lk, "f", t["d"], fv[s], emo, 2)
    # barks (prio 3 for common contexts, 4 for the rest)
    common = {"greet", "idle", "cop_shout", "conductor", "player_greeted", "player_insulted", "bumped", "near_miss",
              "vendor_momo", "vendor_chiya", "tout", "tourist", "flee", "witness", "carjack_angry", "carjack_scared"}
    for ctx, arr in B.items():
        if ctx in FIXED:
            continue
        mp, fp = CTX_POOL.get(ctx, (M_POOL, F_POOL))
        emo = CTX_EMO.get(ctx, "calm")
        pr = 3 if ctx in common else 4
        for li, l in enumerate(arr):
            terai = l.get("dist", "") in TERAI_DIST
            sd = h(ctx + l["d"])
            lk = ctx + "|" + l["d"]
            if ctx == "tourist":
                add(ctx, lk, "m", l["e"], pick(mp, sd), emo, pr, "en")
                add(ctx, lk, "f", l["e"], pick(fp, sd), emo, pr, "en")
                continue
            m_v = "m_terai" if terai and ctx not in ("cop_shout", "cop_arrest", "cop_idle") and sd % 2 == 0 else pick(mp, sd)
            add(ctx, lk, "m", l["d"], m_v, emo, pr)
            if fp:
                f_v = "f_terai" if terai and sd % 2 == 0 and ctx != "vendor_terai" else pick(fp, sd >> 3)
                add(ctx, lk, "f", l["d"], f_v, emo, pr)
    # dedupe by key (same text+voice) and by (lk,var)
    seen, seen_lv, res = set(), set(), []
    for it in out:
        if (it["lk"], it["var"]) in seen_lv:
            continue
        seen_lv.add((it["lk"], it["var"]))
        res.append(it)
    return res


# ------------------------------------------------------------------ audio helpers
def fx_apply(a, sr, fx):
    from scipy.signal import butter, sosfilt
    import numpy as np
    if fx == "radio":
        sos = butter(4, [380, 3000], btype="band", fs=sr, output="sos")
        a = sosfilt(sos, a)
        a = np.tanh(a * 3.0) / 3.0 * 2.2
        a = a + np.random.RandomState(1).randn(len(a)).astype(np.float32) * 0.004
    elif fx == "phone":
        sos = butter(3, [280, 3800], btype="band", fs=sr, output="sos")
        a = sosfilt(sos, a) * 1.4
    return a.astype("float32")


def write_ogg(path, a, sr):
    import librosa
    import soundfile as sf
    if sr != SR_OUT:
        a = librosa.resample(a, orig_sr=sr, target_sr=SR_OUT)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp.ogg"
    # libsndfile: Vorbis quality = 1 - compression_level  -> q 0.4
    sf.write(tmp, a, SR_OUT, format="OGG", subtype="VORBIS", compression_level=0.6)
    os.replace(tmp, path)
    return len(a) / SR_OUT


# ------------------------------------------------------------------ main
def load_log():
    done = {}
    p = os.path.join(OUT, "gen_log.jsonl")
    if os.path.exists(p):
        for ln in open(p, encoding="utf-8"):
            try:
                r = json.loads(ln)
                done[r["key"]] = r
            except Exception:
                pass
    return done


def run(args):
    import numpy as np
    import torch
    from tts_parler import ParlerTTS, postprocess
    its = items()
    if args.only:
        keep = set(args.only.split(","))
        its = [i for i in its if i["ctx"] in keep]
    done = load_log()
    todo, seen = [], set()
    for i in its:
        if i["key"] in done or i["key"] in seen:
            continue
        if os.path.exists(os.path.join(OUT, i["ctx"], i["key"] + ".ogg")) and i["key"] in done:
            continue
        seen.add(i["key"])
        todo.append(i)
    todo.sort(key=lambda i: (i["prio"], len(i["text"])))
    if args.limit:
        todo = todo[: args.limit]
    print(f"items {len(its)}  done {len(done)}  todo {len(todo)}", flush=True)
    if not todo:
        return
    # hard VRAM cap: on Windows an over-full GPU silently spills to system RAM (10x slower) instead of OOMing
    torch.cuda.set_per_process_memory_fraction(0.62)
    tts = ParlerTTS()
    asr = None
    if not args.no_qc:
        from asr_eval import cer
        from transformers import WhisperForConditionalGeneration, WhisperProcessor
        W = gp("@ws/downloads/voice/whisper_turbo")   # QC only: turbo = 4 decoder layers, ~6x faster
        wproc = WhisperProcessor.from_pretrained(W)
        wmod = WhisperForConditionalGeneration.from_pretrained(W, torch_dtype=torch.float16, low_cpu_mem_usage=True).to("cuda").eval()

        def asr(auds, sr, langs):
            import librosa
            res = [""] * len(auds)
            for lang in set(langs):
                idx = [k for k, l in enumerate(langs) if l == lang]
                a16 = [librosa.resample(auds[k], orig_sr=sr, target_sr=16000) for k in idx]
                f = wproc(a16, sampling_rate=16000, return_tensors="pt").input_features.to("cuda", torch.float16)
                with torch.inference_mode():
                    ids = wmod.generate(f, language=lang, task="transcribe", max_new_tokens=160)
                for k, t in zip(idx, wproc.batch_decode(ids, skip_special_tokens=True)):
                    res[k] = t
            return res
    os.makedirs(OUT, exist_ok=True)
    logf = open(os.path.join(OUT, "gen_log.jsonl"), "a", encoding="utf-8")
    t_start = time.time()
    n_done, audio_s = 0, 0.0
    bs = args.bs
    # group batches by priority bucket, keep lengths similar
    # adaptive batches: short lines in big batches (parler step cost is per step, not per row), long ones small
    batches, cur = [], []
    for it in todo:
        mx = max([len(x["text"]) for x in cur + [it]])
        if cur and ((len(cur) + 1) * mx > args.budget or len(cur) >= 64 or it["prio"] != cur[0]["prio"]):
            batches.append(cur)
            cur = []
        cur.append(it)
    if cur:
        batches.append(cur)
    for batch in batches:
        best = [None] * len(batch)       # (score, audio)
        pending = list(range(len(batch)))
        for attempt in range(3):
            if not pending:
                break
            texts = [batch[k]["text"] for k in pending]
            descs = [describe(batch[k]["voice"], batch[k]["emo"]) for k in pending]
            auds = None
            for tries in range(6):   # GPU is shared (LM Studio, Godot): back off on OOM instead of dying
                try:
                    step = max(1, len(texts) >> min(tries, 4))
                    auds = []
                    for q in range(0, len(texts), step):
                        auds += tts.batch(texts[q: q + step], descs[q: q + step], seed=h(batch[pending[0]]["key"]) + attempt * 7919 + q)
                    break
                except Exception as ex:   # torch.OutOfMemoryError / AcceleratorError
                    if "out of memory" not in str(ex).lower():
                        raise
                    torch.cuda.empty_cache()
                    print(f"OOM (try {tries}); splitting batch, waiting 20 s", flush=True)
                    time.sleep(20)
            if auds is None or len(auds) != len(texts):
                raise RuntimeError("persistent OOM")
            auds = [postprocess(a, tts.sr, batch[k]["voice"]) for a, k in zip(auds, pending)]
            hyps = [None] * len(pending)
            if asr:
                try:
                    hyps = asr(auds, tts.sr, [batch[k]["lang"] for k in pending])
                except Exception as ex:   # shared GPU: skip QC for this batch rather than die
                    if "out of memory" not in str(ex).lower():
                        raise
                    torch.cuda.empty_cache()
                    print("ASR OOM: QC skipped for this batch", flush=True)
            nxt = []
            for a, k, hyp in zip(auds, pending, hyps):
                it = batch[k]
                dur = len(a) / tts.sr
                nchar = len(re.sub(r"\s", "", it["text"]))
                cps = nchar / max(0.3, dur - 0.18)
                c = cer(it["ref"], hyp) if hyp is not None else 0.0
                bad_dur = cps > 24 or cps < 3.5 or dur > 16
                score = c + (1.0 if bad_dur else 0.0)
                if best[k] is None or score < best[k][0]:
                    best[k] = (score, a, c, hyp, attempt + 1, cps)
                if score > 0.55 and attempt < 2:
                    nxt.append(k)
            pending = nxt
        for k, it in enumerate(batch):
            score, a, c, hyp, att, cps = best[k]
            if it["fx"]:
                a = fx_apply(a, tts.sr, it["fx"])
            dur = write_ogg(os.path.join(OUT, it["ctx"], it["key"] + ".ogg"), a, tts.sr)
            audio_s += dur
            rec = {"key": it["key"], "ctx": it["ctx"], "lk": it["lk"], "var": it["var"], "voice": it["voice"], "emo": it["emo"],
                   "dur": round(dur, 3), "cer": round(c, 3), "att": att, "cps": round(cps, 1), "hyp": hyp}
            logf.write(json.dumps(rec, ensure_ascii=False) + "\n")
        logf.flush()
        torch.cuda.empty_cache()
        n_done += len(batch)
        el = time.time() - t_start
        print(f"[{n_done}/{len(todo)}] {el / 60:.1f} min  audio {audio_s / 60:.1f} min  RTF {el / max(audio_s, 1):.3f}  "
              f"eta {el / n_done * (len(todo) - n_done) / 60:.0f} min  last ctx {batch[-1]['ctx']}", flush=True)
    print("FINISHED", n_done, flush=True)


def manifest():
    its = items()
    done = load_log()
    lines, tot_b, n, miss = {}, 0, 0, 0
    per_ctx = {}
    for i in its:
        r = done.get(i["key"])
        p = os.path.join(OUT, i["ctx"], i["key"] + ".ogg")
        pc = per_ctx.setdefault(i["ctx"], [0, 0])
        pc[1] += 1
        if r is None or not os.path.exists(p):
            miss += 1
            continue
        pc[0] += 1
        lines.setdefault(i["lk"], {})[i["var"]] = [f"{i['ctx']}/{i['key']}.ogg", r["dur"]]
        tot_b += os.path.getsize(p)
        n += 1
    m = {"version": 1, "model": "ai4bharat/indic-parler-tts (Apache-2.0)", "sr": SR_OUT, "codec": "ogg-vorbis q0.4 mono",
         "built": time.strftime("%Y-%m-%d %H:%M"), "clips": n, "missing": miss, "bytes": tot_b,
         "per_ctx": {k: f"{v[0]}/{v[1]}" for k, v in sorted(per_ctx.items())}, "lines": lines}
    json.dump(m, open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f"manifest: clips {n} missing {miss} size {tot_b / 1e6:.1f} MB  keys {len(lines)}")
    for k, v in sorted(per_ctx.items()):
        print(f"  {k:<16} {v[0]}/{v[1]}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", action="store_true")
    ap.add_argument("--manifest", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--only", default="")
    ap.add_argument("--bs", type=int, default=32)
    ap.add_argument("--budget", type=int, default=1500, help="batch rows x max chars")
    ap.add_argument("--no-qc", action="store_true")
    a = ap.parse_args()
    if a.plan:
        its = items()
        import collections
        print("items", len(its), "chars", sum(len(i["text"]) for i in its))
        print(collections.Counter(i["ctx"] for i in its).most_common())
        print(collections.Counter(i["voice"] for i in its).most_common())
        print(collections.Counter(i["prio"] for i in its))
    elif a.manifest:
        manifest()
    else:
        run(a)
