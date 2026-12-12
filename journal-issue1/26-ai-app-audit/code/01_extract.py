"""Per snapshot: list root-level *_REVIEW.html apps, extract realData literal and engine texts, write work/S?_features.jsonl and work/S?_realdata/<app>.txt (JS literal). Restartable (skips done snapshots)."""
import sys, os, json, re
from common import *
def extract(s):
    f = {}
    m = re.search(r"realData\s*:\s*\{", s)
    if m:
        a = m.end() - 1; b = scan_balanced(s, a)
        f["realData_txt"] = s[a:b] if b else None
    else: f["realData_txt"] = None
    def fn(name_pat):
        m = re.search(name_pat, s)
        if not m: return None
        a = s.find("{", m.end() - 1); b = scan_balanced(s, a)
        return s[m.start():b] if b else None
    f["computeCore"] = fn(r"computeCore\(trials\)\{")
    f["trimfill_run"] = fn(r"TrimFillEngine=\{")
    f["cont_engine"] = fn(r"ContinuousMDEngine=\{")
    f["len"] = len(s)
    f["vendor_scripts"] = re.findall(r'<script[^>]*src="(vendor/[^"]+)"', s)
    f["has_RapidMeta"] = "RapidMeta" in s
    return f
if __name__ == "__main__":
    for snap in sys.argv[1:] or ["S1", "S2"]:
        out = os.path.join(WORK, f"{snap}_features.jsonl")
        if os.path.exists(out) and os.path.getsize(out) > 0: print(snap, "done, skip"); continue
        names = list_apps(snap); os.makedirs(os.path.join(WORK, f"{snap}_realdata"), exist_ok=True)
        print(snap, SNAP[snap][:9], len(names), "apps", flush=True)
        eng = {}
        with open(out + ".tmp", "w", encoding="utf-8") as fo:
            for i, (n, s) in enumerate(iter_blobs(snap, names)):
                if s is None: fo.write(json.dumps({"app": n, "error": "blob"}) + "\n"); continue
                f = extract(s)
                rd = f.pop("realData_txt")
                if rd: open(os.path.join(WORK, f"{snap}_realdata", n + ".txt"), "w", encoding="utf-8").write(rd)
                rec = {"app": n, "class": app_class(n), "len": f["len"], "has_realData": rd is not None, "realData_len": len(rd) if rd else 0,
                       "vendor_scripts": f["vendor_scripts"], "has_RapidMeta": f["has_RapidMeta"]}
                for key in ("computeCore", "trimfill_run", "cont_engine"):
                    t = f[key]; rec[key + "_sha"] = sha(t) if t else None; rec[key + "_len"] = len(t) if t else 0
                    if t and (key, rec[key + "_sha"]) not in eng: eng[(key, rec[key + "_sha"])] = t
                fo.write(json.dumps(rec) + "\n")
                if i % 200 == 0: print(i, flush=True)
        os.makedirs(os.path.join(WORK, f"{snap}_engines"), exist_ok=True)
        for (key, h), t in eng.items(): open(os.path.join(WORK, f"{snap}_engines", f"{key}_{h}.js"), "w", encoding="utf-8").write(t)
        os.replace(out + ".tmp", out); print(snap, "variants", len(eng))
