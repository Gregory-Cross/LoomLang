"""One list out of the KEEP lists of the cards: every document is run again, both observers, and its answer is measured here.
python3 -B keep_all.py REF REVIEW_FOLDER DELIVERIES OUTPUT_FOLDER      DELIVERIES holds the authors' folders as 0285/, 0287/, 0292/.
Dropped: a document equal to an earlier one but for batch, start, program, build and map names and the cause of a stop. For the stops of 0287: those whose
paid event, point, second visit and open subjects are those of an earlier one. Dropped too: a document that needs what an earlier one of these had."""
import collections, concurrent.futures as cf, hashlib, json, re, sys
from pathlib import Path
REF, HERE, DEL, OUT = sys.argv[1], *map(Path, sys.argv[2:5])
sys.path.insert(0, str(HERE / "shared"))
import ref
sha = lambda b: hashlib.sha256(b).hexdigest()
def lines(p): return [l for l in p.read_bytes().split(b"\n") if l]
def rows():
    for card in ("0284", "0285", "0287", "0291", "0292"):
        for l in lines(HERE / card / "KEEP.jsonl") if (HERE / card / "KEEP.jsonl").exists() else ():
            r = json.loads(l)
            if isinstance(r.get("document"), dict): raw = ref.raw(r["document"])
            elif card == "0285":
                f, n = r["document"].split()[0].rsplit(":", 1); p = DEL / card / f
                d = json.loads(lines(p if p.exists() else HERE / card / f)[int(n) - 1])
                raw = bytes.fromhex(d["bad_hex"]) if "bad_hex" in d else d["document"].encode()
            elif "file" in r:
                f = r["file"].split()[0]; p = HERE / card / f
                raw = lines(p if p.exists() else DEL / card / f)[r["line"] - 1]
            else: raw = (HERE / card / r["document"]).read_bytes()
            want = r.get("sha256") or r.get("sha256_of_line_without_LF")
            assert want is None or want in (sha(raw), sha(raw + b"\n")), (card, r["name"])
            yield card, r, raw
def price(rs):
    e = [x for x in rs if x["kind"] == "private-event"]
    return (*(e[-1]["committed_pair"] if e else (0, 0)), sum("commit" in x["terminal"] for x in e))
def measure(row):
    card, r, raw = row; got = {o: ref.run(REF, raw, o) for o in ("ordinary", "linked-exact")}
    observer = r.get("observer", "ordinary"); code, out, err = got[observer]; rs = ref.records(out)
    a = dict(card=card, name=r["name"], why=r["why"], observer=observer, exit=code)
    if code or err: a.update(ending="refused", message=err.strip())
    elif rs[-1]["kind"] == "pre-entry": a.update(ending="report", report={k: v for k, v in rs[-1].items() if k not in ("batch", "start", "kind")})
    else:
        p = rs[-1]["projection"]; w, c, n = price(rs); s = next((x["terminal"]["stop"] for x in rs[::-1] if "stop" in x.get("terminal", {})), None)
        a["ending"] = "return" if "result" in p else "failure" if "failure" in p else "cut " + p["stop"]["axis"] if "axis" in p["stop"] else "stop"
        a.update(result=p.get("result", p.get("failure")), W=w, C=c, paid=n)
        if s: a["place"] = [s["definition"], s["occurrence"], s["visit"]]
        if a["ending"] == "stop": a["point"] = s["after"]
        a["cuts"] = sum(x["kind"] == "private-structure" and "cut" in x.get("structure", x.get("event", "")) for x in rs)
    a["streams"] = {o: sha(g[1]) for o, g in got.items() if g[1]}
    try:
        d = json.loads(raw); d.pop("batch"); d.pop("start")
        for k in ("program", "build", "admission_map", "admission"): d["context"].pop(k, None)
        if isinstance(d["context"].get("schedule"), dict): d["context"]["schedule"].pop("cause", None)
        same = sha(json.dumps(d).encode())
    except Exception: same = sha(raw)
    if code: same = sha(raw)  # the refused member may be a name
    group = None
    if card == "0287" and a["ending"] == "stop":
        m = re.match("author's S[0-9]+: ([^,]+),(.*)", r["why"]); x = re.match("a stop at the second visit of (.*)", r["why"])
        group = (m[1], a["point"], "later visit" in m[2], "subject open" in m[2]) if m else (x[1], a["point"], True, False) if x else None
    # what the card's own list says must be what is measured here
    differ = {k: [r[k], v] for k, v in (("W", a.get("W")), ("C", a.get("C")), ("paid", a.get("paid"))) if card in ("0287", "0292") and r.get("ending") != "tool-error" and r.get(k) != v}
    want = r.get("exit", r.get("expected_exit"))
    if want is not None and want != code: differ["exit"] = [want, code]
    if card == "0285" and "message" in r and a["ending"] == "refused" and r["message"] != a["message"]: differ["message"] = [r["message"], a["message"]]
    if card == "0291" and "W" in a and "paid" in r and [a["W"], a["C"]] != r["paid"]: differ["paid"] = [r["paid"], a["W"], a["C"]]
    if card == "0284" and (a["W"], a["C"]) != tuple(r["paid"]): differ["paid"] = [r["paid"], a["W"], a["C"]]
    return a, raw, same, group, differ
def main():
    with cf.ThreadPoolExecutor(4) as pool: got = list(pool.map(measure, rows()))
    seen, groups, kept, dropped = {}, {}, [], collections.Counter()
    for a, raw, same, group, differ in got:
        if differ: print("DIFFERS", a["card"], a["name"], differ)
        if same in seen: dropped[a["card"], "same as " + seen[same]] += 1; continue
        seen[same] = a["card"] + " " + a["name"]
        if group and group in groups: dropped[a["card"], "same kind of stop"] += 1; continue
        groups[group] = 1
        try: a["document"] = raw.decode()
        except UnicodeDecodeError: a["document_hex"] = raw.hex()
        kept.append(a)
    size, part, f = 0, 0, None
    for a in kept:
        l = json.dumps(a, ensure_ascii=False).encode() + b"\n"
        if f is None or size + len(l) > 240000:
            part += 1; size = 0; f = open(OUT / ("KEEP-ALL-%02d.jsonl" % part), "wb")
        f.write(l); size += len(l); f.flush()
    print("rows", len(got), "different from the card's list", sum(bool(x[4]) for x in got), "kept", len(kept), "dropped", len(got) - len(kept))
    for k, n in sorted(collections.Counter((a["card"], a["ending"]) for a in kept).items()): print("  %s %-18s %d" % (*k, n))
    for k, n in sorted(dropped.items()): print("  dropped", *k, n)
if __name__ == "__main__": main()
