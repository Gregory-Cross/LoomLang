#!/usr/bin/env python3
"""Compare only what an evaluator says in public: the ending, the result and the amounts paid.
This is not the test of the records. It never says PASS and never ends with exit 0. See README.md."""
import argparse, json, pathlib, sys, tempfile
import run

def unique(pairs):
    d = dict(pairs)
    if len(d) != len(pairs): raise ValueError("a member stands twice")
    return d
def text(x): return json.dumps(x, sort_keys=True, ensure_ascii=False)     # keeps 1, 1.0, true and "1" apart
def expected(answer):
    """A stored answer in the form of the line that the evaluator prints."""
    x = dict(answer); x["paid"] = dict(zip(("work", "construction"), x["paid"]))
    x["end"] = "returned" if "result" in x else "cut" if "axis" in x["stop"] else "interrupted"
    return x
def judge(want, got, said):
    if got["status"] != "COMPLETE": return got["status"]
    if got["exit"] or got["stderr_bytes"]: return f"DIFFERENT: exit {got['exit']}, {got['stderr_bytes']} bytes on standard error"
    try:
        line = bytes(said).decode("utf-8")
        if line.count("\n") > 1 or not line.strip(): raise ValueError("not exactly one line")
        x = json.loads(line, object_pairs_hook=unique)
        if type(x) is not dict: raise ValueError("not an object")
    except ValueError as why: return f"DIFFERENT: no answer that can be read ({why})"
    wrong = [k for k in sorted(set(want) | set(x)) if k not in x or k not in want or text(x[k]) != text(want[k])]
    return "DIFFERENT: " + ", ".join(wrong) if wrong else "SAME ANSWER"

def main(argv=None):
    if hasattr(sys, "set_int_max_str_digits"): sys.set_int_max_str_digits(0)
    args = list(sys.argv[1:] if argv is None else argv); cut = args.index("--") if "--" in args else len(args)
    p = argparse.ArgumentParser(description=__doc__); p.add_argument("--case", action="append", default=[]); p.add_argument("--timeout", type=float, default=20)
    opt = p.parse_args(args[:cut]); exe = args[cut + 1:]
    if not exe: p.error("supply evaluator command after --")
    try: rows = run.load()
    except (OSError, ValueError, KeyError) as why: print("SET ERROR:", why, file=sys.stderr); return 2
    if set(opt.case) - rows.keys(): p.error("unknown case")
    same = total = 0
    with tempfile.TemporaryDirectory() as folder:
        for name, (r, _, raw) in rows.items():
            if opt.case and name not in opt.case: continue
            start = pathlib.Path(folder) / "start.json"; start.write_bytes(raw)
            for observer, flags in (("ordinary", []), ("linked-exact", ["--linked-exact"])):
                said = bytearray(); got = run.capture([*exe, *flags, str(start)], b"", opt.timeout, 1 << 20, said)
                verdict = judge(expected(r[observer]["answer"]), got, said); print(name, observer, verdict, flush=True)
                total += 1; same += verdict == "SAME ANSWER"
    whole = 2 * len(rows); code = 1 if same != total else 3 if total != whole else 4
    word = {1: "FAILED", 3: "NOT THE WHOLE SET", 4: "ANSWERS ONLY"}[code]
    print(f"{word}: {same} of {total} answers are the same, {whole} in the set. RECORDS NOT COMPARED: this is not a pass of run.py.")
    return code

if __name__ == "__main__": sys.exit(main())
