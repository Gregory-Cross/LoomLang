"""C on edition 4, and program 08 of the shelf on edition 3, with the same certificates. usage: primes.py EVALUATOR PRIMES.jsonl SHELF08 C_PROGRAM {e3|e4} DIGITS..."""
import json, sys
from loomkit import Case, start, run
def cert(p):
    if p == {"leaf": True}: return Case("pcert", 0, ())
    return Case("pcert", 1, (p["g"], tuple((r["q"], r["k"], r["t"], cert(r["proof"])) for r in p["factors"])))
if __name__ == "__main__":
    ev, primes, old, new, ed = sys.argv[1:6]
    rows = {r["digits"]: r for r in map(json.loads, open(primes))}
    rows[1] = {"n": 7, "proof": json.load(open(old.replace("program.json", "input-1.json")))["data"]["evidence"]["proof"]}
    doc = json.load(open(old if ed == "e3" else new)); prof = "a3b-pair" if ed == "e3" else "a4-pair"
    for d in map(int, sys.argv[6:]):
        r = rows[d]; print(json.dumps({"edition": ed, "digits": d, "bits": r["n"].bit_length(), **run(ev, start(doc, (r["n"], Case("claim", 0, cert(r["proof"]))), prof), 110)}, ensure_ascii=False), flush=True)
