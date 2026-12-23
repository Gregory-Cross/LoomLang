"""python3 -B change2.py E3-FOLDER page|both   trial change 2: the decided rule for names. `page` changes the page alone, `both` also the descriptor's own words
(`names` and one rule text; its `contract` is a word for word copy and stays) and the files that hold the descriptor's digest."""
import hashlib, json, sys, pathlib
f, what = pathlib.Path(sys.argv[1]), sys.argv[2]
p, d = f/"EDITION.md", f/"descriptor.json"
t, raw = p.read_bytes().decode(), d.read_bytes()
def put(a, b):
    global t
    assert t.count(a) == 1, a
    t = t.replace(a, b)
put("K0 and H0 are labels.", "The labels are K0 and H0 and no others.")
put("Stage resolved tag and one slot even on a hit.", "Stage resolved tag and one slot, also when an equal case is there already.")
put("Fresh backing on formation hits too.", "Every formation gets fresh backing, also when an equal value is there already.")
put("SOURCE · A06–08. Seed every catalogue natural and the rooted compound closure. Reuse equal rooted constants first.",
    "SOURCE · A06–08, except for the names of formed values. Seed every catalogue natural and the rooted compound closure. For the empty tuple and for none reuse an equal rooted entry first.")
put(' With no such seed the first computed zero takes ["formed",k] like any miss. One counter from 1 advances only on committed misses. Keep exact natural digits, ordered child names and resolved case tag plus payload name as disjoint durable keys. A hit keeps the name and records interned true. One case slot',
    " One case slot")
put("SOURCE · LINE69, historical text before B04 and B14.",
    'SOURCE · Names of formed values, decided by the owner. The k-th value formed in a run is written ["formed",k]. This holds also when it equals an earlier formed value, a value of the document, zero, none or the empty tuple. '
    "One count from 1 covers tuples, cases and naturals together and advances only at a Commit. No event has the member `interned`. "
    "What the contract says under 42, 44, 50 and 121 about hits, and about an equal value that keeps its name, doesn't hold for these two names.\n\n"
    "SOURCE · LINE69, historical text before B04 and B14.")
put("with the changes that E3-e names.", "with the changes that this page names.")
put("ZeroSeed and ZeroNew separate the two zero names and subsequent ordinals.", "ZeroSeed and ZeroNew separate the name of a seeded zero from the name of a formed one.")
if what == "both":
    x = json.loads(raw)
    x["names"].update(counter="one per run, every formation, advance at commit only", hit="none, an equal value never lends its name", miss="every formation, formed ordinal, no member interned",
        zero='catalogue zero uses ["canonical","natural-zero"] exclusively, a formed zero uses its formed ordinal')
    x["rows"]["case.form"]["rule"] = "Stage resolved tag and one slot, also when an equal case is there already."
    new = json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()+b"\n"
    old, now = (hashlib.sha256(b).hexdigest() for b in (raw, new))
    d.write_bytes(new); put(old, now)
    for name in ("checks.json", "SST-map.json", "byte-cases.json"):
        b = (f/name).read_bytes(); print(name, b.count(old.encode()), "digests"); (f/name).write_bytes(b.replace(old.encode(), now.encode()))
p.write_bytes(t.encode())
