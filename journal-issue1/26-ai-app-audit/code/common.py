"""Shared helpers: read-only git access to the rapidmeta-finerenone repository and JS brace scanning."""
import subprocess, os, re, hashlib, json, sys, io
REPO = os.environ.get("RAPIDMETA_DIR") or os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "rapidmeta-finerenone"))
SNAP = {"S1": "a9fac2113d98c8f6a18dc393d6c8ffe09e1ea048", "S2": "456ed6a48680ddee8897cf300f7254339d1cfff5",
        "S3": "20413dcc9aa466e487ab1dbefff37007efa9bcfd"}  # public main, 12 Dec 2026 (added after review; point RAPIDMETA_DIR at a clone that holds it)
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
RES = os.path.join(ROOT, "results"); WORK = os.path.join(ROOT, "work"); FIG = os.path.join(ROOT, "figures")
for d in (RES, WORK, FIG): os.makedirs(d, exist_ok=True)
def git(*a, text=True):
    r = subprocess.run(["git", "-C", REPO] + list(a), capture_output=True)
    if r.returncode: raise RuntimeError(r.stderr.decode("utf-8", "replace"))
    return r.stdout.decode("utf-8", "replace") if text else r.stdout
def list_apps(snap):
    names = git("ls-tree", "--name-only", SNAP[snap]).split("\n")
    return sorted(n for n in names if n.endswith("_REVIEW.html"))
def iter_blobs(snap, names):
    """stream blobs through one git cat-file --batch process"""
    p = subprocess.Popen(["git", "-C", REPO, "cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    for n in names:
        p.stdin.write((f"{SNAP[snap]}:{n}\n").encode()); p.stdin.flush()
        hdr = p.stdout.readline().decode().split()
        if len(hdr) < 3 or hdr[1] != "blob": yield n, None; continue
        size = int(hdr[2]); data = p.stdout.read(size); p.stdout.read(1)
        yield n, data.decode("utf-8", "replace")
    p.stdin.close(); p.wait()
def scan_balanced(s, i, open_ch="{", close_ch="}"):
    """s[i]==open_ch; return index after the matching close, skipping JS strings and comments; None if unbalanced"""
    d = 0; n = len(s); j = i
    while j < n:
        c = s[j]
        if c in "\"'`":
            q = c; j += 1
            while j < n and s[j] != q:
                if s[j] == "\\": j += 1
                j += 1
        elif c == "/" and j + 1 < n and s[j+1] == "/":
            j = s.find("\n", j); j = n if j < 0 else j
        elif c == "/" and j + 1 < n and s[j+1] == "*":
            j = s.find("*/", j); j = n if j < 0 else j + 1
        elif c == open_ch: d += 1
        elif c == close_ch:
            d -= 1
            if d == 0: return j + 1
        j += 1
    return None
def norm(t): return re.sub(r"\s+", "", t)
def sha(t): return hashlib.sha256(norm(t).encode()).hexdigest()[:12]
def app_class(n):
    if n.endswith("_AUTO_FULL_REVIEW.html"): return "AUTO_FULL"
    if "_AUTO" in n and n.endswith("_REVIEW.html"): return "AUTO"
    return "curated"
