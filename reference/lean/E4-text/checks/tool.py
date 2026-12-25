#!/usr/bin/env python3
"""Does `textcheck4` say yes to the eighteen texts, and no where the language or edition 4's reader does?

    python3 -B checks/tool.py             builds ../Check.lean and tries it
    python3 -B checks/tool.py --faults    plants faults in copies of Check.lean; each must be noticed"""
import contextlib, io, json, shutil, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE.parent / "E3/checks"), str(HERE.parents[2] / "compiler/m2/machine")]
import a1_emit
from build import run

WRONG = [('| "add" => pure PrimOp.add |', '| "add" => pure PrimOp.sub |'), ("pure (.prim o a b)", 'pure (.prim (if o = "add" then "sub" else o) a b)')]      # both readers of Check.lean read a sum as a difference
FAULTS = [("the language isn't asked", "accepted, not refused: the language", [('| .error e => some s!"the language refuses the document: {e}"', "| .error _ => none")]),
          ("the calls keep their old numbers", "ANOTHER PROGRAM", [("| .call s f es => .call s (π f)", "| .call s f es => .call s f")]),
          ("a wrong reader: the comparison sees it", "refused: ANOTHER PROGRAM", WRONG),
          ("a wrong reader, and nothing compares", "accepted, not read, but", [*WRONG, ('then some "ANOTHER PROGRAM THAN EDITION 4\'S READER FINDS"', "then none")])]


def other(name, old, new, text_too):
    """A document of texts/ with other words, and the text that belongs to it: the compiler's own, or the kept one with the same change and the digest of the document."""
    doc, text = ((HERE / "texts" / (name + e)).read_bytes() for e in (".json", ".c.txt"))
    was, doc = a1_emit.prepare(doc, "ordinary")[2]["subject"], doc.replace(b'"%s"' % old, b'"%s"' % new)
    if text_too:
        text = text.replace(b'"%s"' % old, b'"%s"' % new).replace(b'.%s"' % old, b'.%s"' % new).replace(was.encode(), a1_emit.prepare(doc, "ordinary")[2]["subject"].encode())
    return doc, text if text_too else a1_emit.emit(doc, "production")[0]


def cases():
    """A document, a text, and the beginning of what must be said."""
    texts = [((HERE / "texts" / f"{d.stem}.json").read_bytes(), (HERE / "texts" / f"{d.stem}.c.txt").read_bytes(), "accepted") for d in sorted((HERE / "texts").glob("*.json"))]
    sub = other("shelf", b"add", b"sub", False)
    turned = json.loads((HERE / "texts/turns.json").read_bytes())       # its definitions in another order than the text's
    turned["program"]["definitions"] = dict(reversed(turned["program"]["definitions"].items()))
    turned = json.dumps(turned).encode()
    return [*texts, (*sub, "accepted"), (turned, a1_emit.emit(turned, "production")[0], "accepted"), (*other("sum", b"done", b"entry", True), "refused: the language refuses the document"),
            ((HERE / "texts/shelf.json").read_bytes(), sub[1], "read, but another")]


def check(place=HERE):
    code, out, _ = run(["lake", "build", "textcheck4"], place)
    if code or "warning:" in out:
        print(out[-1500:] + "tool: it doesn't build")
        return False
    with tempfile.TemporaryDirectory() as tmp:
        rows = cases()
        for i, (doc, text, _) in enumerate(rows):
            (Path(tmp) / f"{i}.json").write_bytes(doc), (Path(tmp) / f"{i}.c").write_bytes(text)
        (Path(tmp) / "list").write_text("".join(f"{i}.json {i}.c\n" for i in range(len(rows))))
        code, out, _ = run([str(place / ".lake/build/bin" / ("textcheck4.exe" if sys.platform == "win32" else "textcheck4")), "list"], tmp)
    said = out.splitlines()
    wrong = [f"{i}: {s.rsplit(' ', 1)[0]}, not {want}" for i, (s, (*_, want)) in enumerate(zip(said, rows)) if not s.startswith(want)]
    good = not wrong and len(said) == len(rows) + 1 and code == 1 and sum(w == "accepted" for *_, w in rows) == 20
    print(f"tool: {len(rows)} pairs, " + ("each as it must be" if good else "WRONG " + "; ".join(wrong) + out[-300:] * (not wrong)))
    return good


def faults():
    missed = 0
    for name, word, edits in FAULTS:
        with tempfile.TemporaryDirectory() as tmp:
            for e in ("E3", "E4"):
                (Path(tmp) / e).symlink_to(HERE.parent / e)
            copy = Path(tmp) / HERE.name
            shutil.copytree(HERE, copy, ignore=shutil.ignore_patterns("__pycache__"))
            text = (copy / "Check.lean").read_text(encoding="utf-8")
            assert all(text.count(old) == 1 for old, _ in edits), f"NOT PLANTED: {name}"
            for old, new in edits:
                text = text.replace(old, new)
            (copy / "Check.lean").write_bytes(text.encode("utf-8"))
            said = io.StringIO()
            with contextlib.redirect_stdout(said):
                good = check(copy)
            seen = not good and word in said.getvalue()
            missed += not seen
            print(f"{'noticed' if seen else 'NOT NOTICED'}: {name}\n    {said.getvalue().strip()[:0 if seen else 700]}".rstrip(), flush=True)
    return not missed


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(0 if (faults() if "--faults" in sys.argv[1:] else check()) else 1)
