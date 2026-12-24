"""python3 corpus.py REPOSITORY OUT.pickle : every start of edition 3 in the repository's JSON files and on the shelf, with the emitter's text of it.
OUT holds a list of (where, start bytes, text or None, the emitter's words). The emitter is only asked for the text; the checker never sees it."""
import json, os, pickle, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
sys.set_int_max_str_digits(0)
REPO = Path(sys.argv[1]).resolve()
sys.path[:0] = [str(REPO / "compiler/m2/machine"), str(REPO / "examples")]
import a1_emit


def starts(x):
    """The starts anywhere inside a JSON value, also inside its strings."""
    todo = [x]
    while todo:
        x = todo.pop()
        if isinstance(x, str) and "a3" in x and "definitions" in x:
            for part in [x, *x.splitlines()]:
                try: todo.append(json.loads(part)); break
                except ValueError: pass
        elif isinstance(x, list): todo += x
        elif isinstance(x, dict):
            if {"program", "context", "pool"} <= set(x) and isinstance(x["context"], dict) and isinstance(x["program"], dict) and "definitions" in x["program"]:
                if isinstance(d := x["context"].get("descriptors"), dict) and str(d.get("profile")).startswith("a3"): yield x
            else: todo += x.values()


def emitted(row):
    where, raw = row
    try: return where, raw, a1_emit.emit(raw, "production")[0], ""
    except Exception as why: return where, raw, None, f"{type(why).__name__}: {why}"[:200]


def main():
    found = {}
    for at in sorted(REPO.rglob("*.json*")):
        if ".git" in at.parts or "cloud-deliveries" in at.parts or not at.is_file(): continue
        text = at.read_text(encoding="utf-8", errors="replace")
        if "a3a-pair" not in text and "a3b-pair" not in text: continue
        for part in ([text] if at.suffix == ".json" else text.splitlines()):
            try: x = json.loads(part)
            except ValueError: continue
            for s in starts(x): found.setdefault(a1_emit.written(s), str(at.relative_to(REPO)))
    import run as shelf
    catalogue = json.loads((REPO / "examples/catalogue.json").read_text())
    for row in catalogue:
        folder = REPO / "examples" / row["name"]
        t = json.loads((folder / "program.json").read_text())
        for i in sorted(folder.glob("input-*.json")): found[shelf.make_start(t, row["kind"], json.loads(i.read_text()))[1]] = "examples/" + folder.name
    with ProcessPoolExecutor(3) as pool: out = list(pool.map(emitted, [(w, r) for r, w in found.items()], chunksize=16))
    Path(sys.argv[2]).write_bytes(pickle.dumps(out))
    print(len(out), "starts,", sum(t is not None for _, _, t, _ in out), "texts")


if __name__ == "__main__": main()
