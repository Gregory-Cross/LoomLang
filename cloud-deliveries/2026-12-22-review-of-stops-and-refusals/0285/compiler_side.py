"""The compiler's reader and image beside the evaluator, on every document of 0285, every neighbour, and my own.
python3 -B compiler_side.py REPO REF FOLDER_OF_0285 OWN.jsonl EMPTY_FOLDER [plant]     Images are trial builds for Linux, see image.py."""
import json, sys
from collections import Counter
from common import *
from image import Image
repo, ref, folder, own, work = sys.argv[1:6]; plant = sys.argv[6:]
I = Image(repo, work)
todo = []
for r in rows(folder):
    b, h = bytes.fromhex(r["bad_hex"]), bytes.fromhex(r["healthy_hex"])
    todo += [("0285 " + r["name"], b, o) for o in BOTH] + [("neighbour " + r["name"], h, r["observer"])]
for l in open(own, encoding="utf-8"): r = json.loads(l); todo.append(("own " + r["name"], r["document"].encode(), r["observer"]))
seen, kinds, where, apart = {}, Counter(), Counter(), []
for name, raw, o in todo:
    if (raw, o) in seen: continue
    code, out, err = evaluator(ref, raw, o); want = answer(code, out, err)
    stage, icode, iout, text = I.refuse(raw, o); seen[raw, o] = 1
    if plant and name == "0285 visit-zero" and o == "linked-exact": iout = iout.replace(b"visit-zero", b"visit-none")
    if text.endswith("not supported yet"): got = "later"
    elif stage != "image": got = "document"
    elif icode == 2 and not iout: m = COUNT.search(text); got = "count " + m.group(1) if m else "document"
    elif icode == 0: got = "the same bytes" if iout == out else "other bytes"
    else: got = "exit %s" % icode
    mine = "count %d" % want[1] if want[0] == "count" else "document" if want[0] in ("document", "screen") else "the same bytes"
    kinds[want[0], got if not got.startswith("count") else "count"] += 1
    if want[0] in ("document", "screen"): where[want[0], stage] += 1
    if got != mine: apart.append((name, o, "evaluator:", want[0], str(want[1])[:200], "| compiler:", stage, got, text[:200]))
print(len(seen), "different pairs of a document and an observer,", I.programs, "images made")
for k, n in sorted(kinds.items()): print("  evaluator", k[0], "| compiler", k[1], n)
print("where the compiler refuses a document that the evaluator calls a document error or screens:", dict(where))
print("apart:", len(apart)); [print("  ", *a) for a in apart]
