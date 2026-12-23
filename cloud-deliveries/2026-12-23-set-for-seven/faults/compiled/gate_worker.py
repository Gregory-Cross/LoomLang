"""TREE STARTS.jsonl PART OF -> JSON lines [key, observer, mode, answer]: what the modules of p2_gate.py in TREE say of each start. The row is made here from the
start itself, since the tree has no table of stored starts E4-A4; so the answer is that of a tree whose table has this very start."""
import json, sys
from hashlib import sha256
from pathlib import Path
import common
tree, path, part, of = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
_, a1_emit = common.compiler(tree)
sys.path[:0] = [str(tree / "compiler/m2/integration"), str(tree / "compiler/m2")]
import p2_gate
from p2_receive import Enter, Report, Several
IMAGE = b"image"
sha = lambda b: sha256(b).hexdigest()


def row(raw, observer, mode, meta, wire):
    return dict(suite="E4-A4", fixture_key="k", variant="v", observer=observer, build_mode=mode, profile="a4-pair", source=dict(bytes=len(raw), sha256=sha(raw)),
                emitted_offer=dict(bytes=len(wire), sha256=sha(wire)), only_reports=meta["export"] == p2_gate.NO_RECORD)


for key, raw in common.starts(path)[part::of]:
    for mode in common.MODES:
        kept, meta = [], None
        try: meta = a1_emit.emit(raw, mode, None, kept.append)[1]
        except Exception: pass
        for o in common.OBSERVERS:
            if meta is None: print(json.dumps([key, o, mode, "no image"])); continue
            try:
                wire = a1_emit.prepare(raw, o)[1]
                a = p2_gate.release(wire=wire, row=row(raw, o, mode, meta, wire), start=raw, frame=wire, record=kept[0] if kept else None,
                                    manifest=dict(meta, source=sha(raw), profile="a4-pair", mode=mode, plant=None), approved=sha(IMAGE), image=IMAGE)
            except Exception as why: print(json.dumps([key, o, mode, f"withheld: the gate stopped with {type(why).__name__}: {why}"[:200]])); continue
            if type(a) is p2_gate.Release: said = "released: " + type(a.answer).__name__
            elif type(a) is p2_gate.Withheld: said = f"withheld: {a.part}: {a.reason}" + ("" if a.detail is None or a.part == "image" else " " + str(getattr(a.detail, "failures", getattr(a.detail, "reason", ""))))[:200]
            else: said = "withheld: " + type(a).__name__
            print(json.dumps([key, o, mode, said]))
