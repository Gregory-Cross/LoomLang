"""gate.py TREE [N] : the gate on rows of edition 4 that I make here: N starts of the set, their records and manifests by the compiler's own bundle(), a table of
stored starts in a temporary tree, a made-up image. The whole way of the launcher is asked: p2_runs.order, then p2_runs.ask. Each right launch must be
released; each change below must be withheld (or stop) and must say why."""
import sys, json, pathlib, tempfile, hashlib, random, collections, copy, shutil
P = pathlib.Path; TREE = P(sys.argv[1]).resolve(); N = int(sys.argv[2]) if len(sys.argv) > 2 else 25; sys.dont_write_bytecode = True
T = TREE / "compiler/m2/editions/E4/tests"; tmp = P(tempfile.mkdtemp()); shutil.copytree(TREE / "compiler/m2/integration", tmp / "m2/integration"); (tmp / "m2/frozen/A1/addenda/E4-A4").mkdir(parents=True)
sys.path[:0] = [str(TREE / "compiler/m2/machine"), str(tmp / "m2/integration")]
import a1_bundle, a1_emit, p2_runs as G
sha = lambda b: hashlib.sha256(b).hexdigest(); bind = lambda b, p: dict(bytes=len(b), sha256=sha(b), path=p); R = random.Random("gate")
D = {json.loads(l)["start"]: l + b"\n" for l in (T / "starts.jsonl").read_bytes().split(b"\n")[:-1]}
def table(rows): (tmp / "m2/frozen/A1/addenda/E4-A4/CONTROLS.json").write_bytes(json.dumps(dict(rows=rows)).encode())
def make(raw, suite="E4-A4"):
    kept = []; _, man = a1_bundle.bundle(raw, "production", None, 0, kept.append); d = json.loads(raw); prof = d["context"]["descriptors"]["profile"]
    _, frame, f = a1_emit.prepare(raw, "ordinary"); man = json.loads(a1_emit.encode(man))
    row = dict(suite=suite, fixture_key=f["key"], variant=d["start"], reading=None, observer="ordinary", build_mode="production", control="none", profile=prof, start=d["start"], source=bind(raw, "s"),
               emitted_offer=bind(frame, "o"), stream=bind(b"stream", "x"), exit=0, reference_stderr=bind(b"", "e"))
    return dict(raw=raw, row=row, frame=frame, record=kept[0] if kept else None, man=man, image=b"image of " + raw[:40] + prof.encode())
def launch(g, rows=None, **c):
    """decision, part, reason"""
    g = dict(g, **c); table(g.get("table", [g["row"]]) if rows is None else rows); row = dict(g["row"], account={}); files = dict(reference_stderr=b"", emitted_offer=g["frame"], export=g["record"])
    plan = dict(a1=dict(mode="production", plant=g.get("plant"), profile=g.get("planned", row["profile"]), gate=G.NAME), g2=dict(gate=G.NAME))
    try: entry = G.order(plan, row, g["man"], g.get("control"), files.get)
    except ValueError as e: return "stops", "", str(e)
    if entry is None: return "NO GATE", "", ""
    if entry["decision"] == "excepted": return "excepted", "", entry["reason"]
    out = G.ask(entry, "own", wire=g.get("wire", g["frame"]), row=row, start=g["raw"], frame=g["frame"], record=g["record"], manifest=g["man"], approved=g.get("approved", sha(g["image"])), image=g["image"])
    assert (out is None) == (entry["decision"] == "withheld"); return entry["decision"], entry.get("part", ""), entry.get("reason", "")
made = []; skipped = collections.Counter()
for n in R.sample(sorted(D), len(D)):
    if len(made) >= N: break
    try: made.append(make(D[n]))
    except (ValueError, KeyError) as e: skipped[str(e)[:50]] += 1
seen = collections.defaultdict(collections.Counter)
def note(what, got): seen[what][" | ".join(x[:95] for x in got)] += 1
for g in made:
    first = launch(g); note("0  right launch", first)
    if first[0] != "released": continue
    raw = g["raw"]; i = R.choice([k for k in range(len(raw) - 1) if raw[k:k + 1].isdigit()]); one = raw[:i] + (b"3" if raw[i:i + 1] != b"3" else b"4") + raw[i + 1:]
    note("1  the start with one digit changed, all else as it was", launch(g, raw=one))
    row = copy.deepcopy(g["row"]); row["source"] = bind(one, "s"); note("2  the same, and the row's own digest changed with it, the table not", launch(g, raw=one, row=row, table=[g["row"]]))
    note("3  the same, and table and manifest changed too: only the offer and the record are of the old start", launch(g, raw=one, row=row, table=[row], man=dict(g["man"], source=sha(one))))
    e3 = json.loads(raw); e3["context"]["descriptors"]["profile"] = "a3b-pair"; old = None
    if not any(s[0] == "prim" and s[1] in ("mul", "divmod", "shl", "shr", "and", "or", "xor") for d in e3["program"]["definitions"].values() for s in d["sites"].values()):
        old = make(json.dumps(e3, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode() + b"\n", "E3-A3B")
        note("4  the image and manifest of the same start under edition 3", launch(g, image=old["image"], man=old["man"], record=old["record"], approved=sha(g["image"])))
        note("5  the same, and the plan approves that image", launch(g, image=old["image"], man=old["man"], record=old["record"]))
        note("6  the same, and the manifest claims start and profile of edition 4", launch(g, image=old["image"], man=dict(old["man"], source=g["man"]["source"], profile="a4-pair"), record=old["record"]))
        note("7  a row of edition 3 under the table of edition 4", launch(old, row=dict(old["row"], suite="E4-A4")))
        note("8  a row of edition 4 that says it is one of edition 3's table", launch(g, row=dict(g["row"], suite="E3-A3B")))
    note("9  another image than the approved one", launch(g, image=g["image"] + b"\0", approved=sha(g["image"])))
    note("10 one byte of the wire", launch(g, wire=g["frame"][:-2] + b" }"[-1:] + b"\n" if False else g["frame"].replace(b'"W":', b'"W":1', 1)))
    note("11 one byte of the record, the manifest as it was", launch(g, record=g["record"][:-1] + b"?"))
    w = g["record"][:-1] + bytes([g["record"][-1] ^ 1]); note("12 one byte of the record, and the manifest with it", launch(g, record=w, man=dict(g["man"], export=sha(w), subject=sha(w))))
    note("14 a table with another stream for this row", launch(g, rows=[dict(g["row"], stream=bind(b"other", "x"))]))
    note("15 a table with the row twice", launch(g, rows=[g["row"]] * 2)); note("16 an empty table", launch(g, rows=[]))
    note("17 a planted image", launch(g, man=dict(g["man"], plant="X"))); note("18 the plan has the profile of edition 3", launch(g, planned="a3b-pair"))
    note("19 the row says only_reports, the table doesn't", launch(g, row=dict(g["row"], only_reports=True), table=[g["row"]]))
    note("20 the other observer in the row", launch(g, row=dict(g["row"], observer="linked-exact"), table=[dict(g["row"], observer="linked-exact")]))
    note("21 the start of another row", launch(g, raw=made[0]["raw"] if g is not made[0] else made[1]["raw"]))
print(len(made), "starts made,", dict(skipped), "couldn't be"); bad = 0
for k in sorted((k for k in seen if k), key=lambda k: int(k.split()[0])):
    print(k); [print("     %3d  %s" % (n, w)) for w, n in seen[k].most_common()]; bad += k[0] != "0" and any(not w.startswith(("withheld", "stops")) for w in seen[k])
print("changes that got through:", bad); shutil.rmtree(tmp)
