"""Whole-file text flags per app and snapshot -> work/S?_flags.jsonl (restartable)."""
import re, json, os, sys
from common import *
PAT = {
 "tf_den_2k_plus_1": r"\(4\*\w+-\w+\*\(\w+\+1\)\)/\(2\*\w+\+1\)",
 "tf_den_2k_minus_1": r"\(4\*\w+-\w+\*\(\w+\+1\)\)/\(2\*\w+-1\)",
 "tf_signed_sort": r"deviations\.sort\(\(a,b\)=>a\.dev-b\.dev\)",
 "tf_abs_sort": r"Math\.abs\(a\.dev\)",
 "dl_unguarded": r"tau2_dl=Q>df\?",
 "dl_guarded": r"tau2_dl=df>0&&Q>df",
 "dl_only_tau2": r"tau2=Q>df\?\(Q-df\)/\(sW-sW2/sW\)",
 "reml_trace": r"_trP=_sW-_sW2/_sW",
 "reml_fn_name": r"remlPool|poolREML|pool_reml|tau2REML",
 "hksj_floor": r"Math\.max\(1,qStar\)|Math\.max\(1,qstar\)|Math\.max\(1,_q",
 "se_floor": r"SE_FLOOR|SEFLOOR|Math\.max\(\w*[sS][eE]\w*,[0-9.]+(?:e-?\d+)?\)",
 "pi_t_k_minus_1": r"tCritPI=k>=[23]\?tQuantile\(1-\(1-confLevel\)/2,k-1\)",
 "pi_t_k_minus_2": r"tQuantile\(1-\(1-confLevel\)/2,k-2\)",
 "z196_for_t": r"df>30\)return1\.96|df>30\?1\.96",
}
CP = {k: re.compile(v) for k, v in PAT.items()}
if __name__ == "__main__":
    for snap in sys.argv[1:] or ["S1", "S2"]:
        out = os.path.join(WORK, f"{snap}_flags.jsonl")
        if os.path.exists(out) and os.path.getsize(out) > 0: print(snap, "done, skip"); continue
        names = list_apps(snap)
        with open(out + ".tmp", "w", encoding="utf-8") as fo:
            for i, (n, s) in enumerate(iter_blobs(snap, names)):
                t = re.sub(r"\s+", "", s)
                rec = {"app": n, "len": len(s), "class": app_class(n),
                       "stub": len(s) < 5000 and ("rm-orphan-redirect" in s or "location.replace" in s),
                       "label_REML": t.count("REML"), "label_DL": t.count("DerSimonian"), "has_TrimFillEngine": "TrimFillEngine" in t,
                       "has_computeCore": "computeCore(trials){" in t, "has_ContinuousMD": "ContinuousMDEngine" in t}
                for k, c in CP.items(): rec[k] = len(c.findall(t))
                fo.write(json.dumps(rec) + "\n")
                if i % 300 == 0: print(snap, i, flush=True)
        os.replace(out + ".tmp", out)
