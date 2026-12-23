"""Is S1 the wire of the evaluator? Every line of the corpus through an own strict reader and an own writer, then
starts made to break it (DEL, U+2028, non-ASCII and private-use names, numbers of 5000 digits, control bytes, escapes).

usage: python3 -B wire_check.py CORPUS.pickle EVALUATOR"""
import json, pickle, subprocess, sys
from collections import Counter
from toy_check import L
sys.set_int_max_str_digits(0)
def strict(b):
    def once(ps):
        d = dict(ps)
        if len(d) != len(ps): raise ValueError("a key twice")
        return d
    def no(x): raise ValueError("no natural: " + x)
    return json.loads(b.decode("utf-8"), object_pairs_hook=once, parse_float=no, parse_constant=no)
def s1(b):
    try: return "same" if L(strict(b)) == b else "OTHER BYTES"
    except (ValueError, UnicodeError) as e: return "refused: " + str(e)[:40]
runs = pickle.load(open(sys.argv[1], "rb")); c = Counter(); where = Counter(); non = 0
for r in runs:
    assert r[5] == b"" or r[5].endswith(b"\n")
    for l in r[5].splitlines(True) if b"\r" not in r[5] else []: v = s1(l); c[v] += 1; non += not l.isascii(); where[r[0]] += v != "same"
print("lines of the corpus:", dict(c), " with bytes above ASCII:", non)
print("lines that are not in the form S1, by group:", {k: v for k, v in where.items() if v})
good = next(r[5] for r in runs if r[0] == "E3-mixed" and r[5]).splitlines(True)[0]
print("planted faults on one line (each must not be 'same'):")
for name, b in {"space after a colon": good.replace(b'":', b'": ', 1), "two keys exchanged": b'{"batch":"E3",' + good[1:].replace(b'"batch":"E3",', b"", 1), "a digit 01": good.replace(b"[1,0]", b"[01,0]", 1),
                "1.0": good.replace(b"[1,0]", b"[1.0,0]", 1), "no LF": good[:-1], "CR LF": good[:-1] + b"\r\n", "key twice": b'{"activation":null,' + good[1:], "\\u0001": good.replace(b'"batch":"E3"', b'"batch":"\\u0001"'), "\\/": good.replace(b'"E3"', b'"E\\/3"', 1)}.items():
    assert b != good; print(f"  {name:22} {s1(b)}"); assert s1(b) != "same"
doc = json.loads(next(r[3] for r in runs if r[1] == "BareArg")); base = json.dumps(doc, ensure_ascii=False, separators=(",", ":"))
def go(text):
    b = text if isinstance(text, bytes) else text.encode(); r = subprocess.run([sys.argv[2], "E3/BareArg", "linked-exact", "program-stdin", str(len(b))], input=b, capture_output=True)
    ls = r.stdout.splitlines(True) if r.stdout else []
    return f"exit {r.returncode} lines {r.stdout.count(b'\n')} {dict(Counter(s1(l + b'\n') for l in r.stdout.split(b'\n')[:-1]))} {r.stderr.decode('utf-8', 'replace').strip()[:80]}"
print("starts made to break it, program name PBareArg replaced:")
for name, x in {"plain": "PBareArg", "DEL U+007F": "P\x7f", "U+0080": "P\x80", "U+2028": "P\u2028", "astral and private use": "P\U0001F9F6\uE000", "U+FFFF": "P\uffff"}.items(): print(f"  {name:24}", go(base.replace("PBareArg", x)))
print("  keys astral / U+FFFF    ", go(base.replace('["a",2]', '["\U0001F9F6",2],["\uffff",2]')))
print("  a control byte 0x01     ", go(base.replace("PBareArg", "P\x01"))); print("  0x1f                    ", go(base.replace("PBareArg", "P\x1f")))
print("  an escape \\u0001        ", go(base.replace("PBareArg", "P\\u0001"))); print("  an escaped quote        ", go(base.replace("PBareArg", 'P\\"')))
print("  a surrogate as bytes    ", go(base.encode().replace(b"PBareArg", b"P\xed\xa0\x80")))
print("  grant W of 5000 digits  ", go(base.replace('"W":4', '"W":' + "9" * 5000)))
print("  literal of 1500 digits  ", go(base.replace('"v0":0', '"v0":' + "7" * 1500)))
