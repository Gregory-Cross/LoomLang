"""Shared by the scripts of this review: paths, the smallest admitted start, one run."""
import json, os, subprocess, sys
S = os.environ.get("REVIEW_SCRATCH", "/tmp/claude-0/-home-user-LoomLang/08d9d66d-496a-5137-927f-223f6bd8c503/scratchpad")
EXE = os.environ.get("EVALUATOR", S + "/ref/evaluator")
DOT = S + "/dot/0231"
REPO = "/home/user/LoomLang"
def enc(d): return json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode()
def base(**over):
    d = {"batch": "B", "start": "S",
         "context": {"admission": "A0", "admission_map": "M", "build": "B0", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a3b-pair"},
                     "export": "b", "program": "P", "schedule": "no-external-interruption", "scope": "serial-root"},
         "builtin_pool": [], "pool": {"v": 1}, "admissions": {"h": "v"}, "offered": ["h"], "grant": {"W": 400, "C": 400},
         "declarations": [], "program": {"entry": "d", "definitions": {"d": {"parameters": ["x"], "root": "n", "sites": {"n": ["local", "d.x"]}}}},
         "selection": ["d", "entry", 1]}
    d.update(over); return d
def raw_run(argv, stdin=b"", exe=None):
    r = subprocess.run([exe or EXE, *argv], input=stdin, capture_output=True, timeout=60)
    return r.returncode, r.stdout, r.stderr.decode("utf-8", "replace").strip()
def run(d, observer="linked-exact", exe=None, key=None, raw=None):
    b = raw if raw is not None else enc(d)
    if key is None: key = f"{d['batch']}/{d['start']}" if isinstance(d, dict) else "B/S"
    code, out, err = raw_run([key, observer, "program-stdin", str(len(b))], b, exe)
    return code, [json.loads(x) for x in out.splitlines()], err
def kind(code, rows, err):
    """What the evaluator said, as one word: admitted, pre-entry, several, B14, document, other."""
    if code == 0 and rows and rows[-1]["kind"] == "pre-entry" and len(rows) == 1: return "pre-entry"
    if code == 0 and rows and rows[-1]["kind"] == "public-projection": return "admitted"
    if code == 2 and not rows:
        if "pre-entry faults" in err: return "several"
        if "live primitive operand" in err: return "B14"
        return "document"
    return "other"
