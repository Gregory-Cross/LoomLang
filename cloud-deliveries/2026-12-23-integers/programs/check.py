"""Rerun every program and compare answers, prices and sizes with answers.json.

python3 check.py BASE4 [TRIAL]            both are folders with a built evaluator
python3 check.py BASE4 [TRIAL] --write    store what was measured, and the start documents
"""
import json, pathlib, re, subprocess, sys
sys.dont_write_bytecode = True
import loom, euclid, det, walks, bits, cert
HERE = pathlib.Path(__file__).resolve().parent
PROGRAMS = {"euclid": euclid, "det": det, "walks": walks, "bits": bits, "cert": cert}

def run(folder, doc):
    data = loom.compact(doc).encode()
    p = subprocess.run([str(folder/"evaluator"), "int/"+doc["start"], "ordinary", "program-stdin", str(len(data))],
                       input=data, capture_output=True, timeout=60)
    if p.returncode: return "refused: " + p.stderr.decode().strip(), [0, 0]
    rows = p.stdout.decode().splitlines()
    end = json.loads(rows[-1])
    if "projection" not in end: return "refused: " + json.dumps(end), [0, 0]
    paid = next((json.loads(r)["committed_pair"] for r in reversed(rows) if '"committed_pair"' in r), [0, 0])
    end = end["projection"]     # a number as result is a JSON number, 0 included
    return str(end["result"]) if "result" in end else "ended: " + json.dumps(end), paid

def parse(s):
    """The text of a result to a Python value; minus.0(m) becomes -m."""
    toks = re.findall(r"-?\d+|[a-z][\w-]*\.\d+|[⟨⟩(),]", s); k = 0
    def go():
        nonlocal k
        t = toks[k]; k += 1
        if t == "⟨":
            out = []
            while toks[k] != "⟩":
                out.append(go())
                if toks[k] == ",": k += 1
            k += 1; return tuple(out)
        if "." in t:
            c, i = t.rsplit(".", 1); k += 1; x = go(); k += 1
            if c == "minus":
                if x <= 0: raise ValueError("minus.0(0)")
                return -x
            return loom.V(c, int(i), x)
        return int(t)
    out = go()
    if k != len(toks) or "".join(toks) != s: raise ValueError(s)
    return out

def good(mod, i, text):
    try: return bool(mod.right(i, parse(text)))
    except (ValueError, IndexError, TypeError, AttributeError): return False      # not of the expected form

def main():
    args = [a for a in sys.argv[1:] if a != "--write"]; write = "--write" in sys.argv
    folders = dict(zip(("a4-pair", "trial-integers"), map(pathlib.Path, args)))
    store = HERE/"answers.json"
    old = json.loads(store.read_text()) if store.exists() else {}
    new, bad, ran, notrun = {}, [], 0, 0
    def note(key, value):
        new[key] = value
        if not write and old.get(key) != value: bad.append(f"{key}: {value}, stored {old.get(key)}")
    for name, mod in PROGRAMS.items():
        for v, (profile, defs, choices, enc) in mod.VARIANTS.items():
            make = lambda i, fault=False: loom.build(defs(fault), enc(i), profile, list(choices.items()), name=f"{name}-{v}")
            doc = make(next(iter(mod.INPUTS.values())))
            file, text = HERE/"starts"/f"{name}-{v}.json", loom.compact(doc)+"\n"
            if write: file.parent.mkdir(exist_ok=True); file.write_text(text)
            elif not file.exists() or file.read_text() != text: bad.append(f"{file.name} isn't what the builder gives")
            note(f"{name} | {v} | shape", loom.shape(doc))
            if profile not in folders: notrun += len(mod.INPUTS); print("NOT RUN:", name, v); continue
            seen = None      # the first input at which the planted fault gives a wrong answer
            for label, i in mod.INPUTS.items():
                out, paid = run(folders[profile], make(i)); ran += 1
                if not good(mod, i, out): bad.append(f"{name} | {v} | {label}: WRONG {out[:300]}")
                note(f"{name} | {v} | {label}", [out, *paid])
                if seen is None and not good(mod, i, run(folders[profile], make(i, True))[0]): seen = label
            if seen is None: bad.append(f"{name} | {v}: the fault wasn't seen")
            note(f"{name} | {v} | fault seen at", seen)
    if write: store.write_text(json.dumps(new, indent=0, ensure_ascii=False)+"\n")
    print("\n".join(bad)); print(f"{ran} runs, {notrun} NOT RUN, {len(bad)} findings")
    sys.exit(bool(bad))
if __name__ == "__main__": main()
