"""Local GLM 5.3 helper for routine / labour work (the project's rule: use the local GLM for mundane tasks).

Reads secrets/llm_config.json (preferred provider, falls back to LM Studio). Never prints the API key.

Single prompt:
  python -I pipeline/glm.py "Write 20 Nepali shop names for hardware stores, one per line"
  python -I pipeline/glm.py -f prompt.txt [-s system.txt] [-o out.txt] [--json] [--max 2000] [--temp 0.7]
Batch (JSONL in, JSONL out; each input line {"id":..., "prompt":..., "system"?:...}):
  python -I pipeline/glm.py --batch in.jsonl --out out.jsonl [--workers 4] [--json]
  (resumable: ids already present in out.jsonl are skipped)
--json asks for JSON-only output and validates it (one retry on parse failure).
"""
try:  # portable repo paths (see galli_paths.py)
    import os as _gos, sys as _gsys
    _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT") or _gos.path.abspath(_gos.path.join(_gos.path.dirname(_gos.path.abspath(__file__)), "..")))
except NameError:  # no __file__ (e.g. pasted into the UE Python console): set GALLI_ROOT
    import os as _gos, sys as _gsys; _gsys.path.insert(0, _gos.environ.get("GALLI_ROOT", _gos.getcwd()))
from galli_paths import gp, PYTHON, BLENDER, UE_CMD  # noqa: E402,F401
import json
import os
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

CFG = os.environ.get("GALLI_LLM_CONFIG") or gp("secrets/llm_config.json")


def providers():
    c = json.load(open(CFG, encoding="utf-8"))
    order = [c.get("preferred", "glm")] + [k for k in c["providers"] if k != c.get("preferred")]
    return [(k, c["providers"][k]) for k in order if c["providers"][k].get("base_url")]


def chat(prompt, system=None, max_tokens=2000, temp=0.7, want_json=False):
    msgs = []
    if system:
        msgs.append({"role": "system", "content": system})
    if want_json:
        prompt += "\n\nReturn ONLY valid JSON, no prose, no code fences."
    msgs.append({"role": "user", "content": prompt})
    last = None
    for name, p in providers():
        body = {"model": p["model"], "messages": msgs, "max_tokens": max_tokens, "temperature": temp}
        req = urllib.request.Request(p["base_url"].rstrip("/") + "/chat/completions", data=json.dumps(body).encode(),
                                     headers={"Authorization": "Bearer " + p.get("api_key", ""), "Content-Type": "application/json"})
        for attempt in range(2):
            try:
                r = json.load(urllib.request.urlopen(req, timeout=p.get("timeout_sec", 60) * 3))
                txt = r["choices"][0]["message"]["content"].strip()
                if want_json:
                    t = txt.strip("`")
                    if t.startswith("json"):
                        t = t[4:]
                    json.loads(t)
                    txt = t.strip()
                return txt
            except Exception as e:  # noqa: BLE001
                last = f"{name}: {type(e).__name__}: {str(e)[:200]}"
                time.sleep(1.5)
    raise RuntimeError("all providers failed: " + str(last))


def main():
    a = sys.argv[1:]
    sys.stdout.reconfigure(encoding="utf-8")

    def opt(k, d=None):
        return a[a.index(k) + 1] if k in a else d

    want_json = "--json" in a
    mx = int(opt("--max", 2000))
    temp = float(opt("--temp", 0.7))
    if "--batch" in a:
        inp, out = opt("--batch"), opt("--out")
        done = set()
        if os.path.exists(out):
            for line in open(out, encoding="utf-8"):
                try:
                    done.add(json.loads(line)["id"])
                except Exception:  # noqa: BLE001
                    pass
        items = [json.loads(l) for l in open(inp, encoding="utf-8") if l.strip()]
        items = [i for i in items if i["id"] not in done]
        f = open(out, "a", encoding="utf-8")

        def run(it):
            try:
                res = chat(it["prompt"], it.get("system"), mx, temp, want_json)
                return {"id": it["id"], "ok": True, "out": res}
            except Exception as e:  # noqa: BLE001
                return {"id": it["id"], "ok": False, "err": str(e)}

        with ThreadPoolExecutor(int(opt("--workers", 4))) as ex:
            for n, res in enumerate(ex.map(run, items), 1):
                f.write(json.dumps(res, ensure_ascii=False) + "\n")
                f.flush()
                if n % 10 == 0:
                    print(f"[glm] {n}/{len(items)}", flush=True)
        print(f"[glm] batch done: {len(items)} new -> {out}")
        return
    if "-f" in a:
        prompt = open(opt("-f"), encoding="utf-8").read()
    else:
        prompt = " ".join(x for x in a if not x.startswith("-") and x not in (opt("-s"), opt("-o"), opt("--max"), opt("--temp")))
    system = open(opt("-s"), encoding="utf-8").read() if "-s" in a else None
    res = chat(prompt, system, mx, temp, want_json)
    if "-o" in a:
        open(opt("-o"), "w", encoding="utf-8").write(res)
        print(f"[glm] wrote {opt('-o')} ({len(res)} chars)")
    else:
        print(res)


if __name__ == "__main__":
    main()
