#!/usr/bin/env python3
"""Check 6: what this folder reads of ../../E3 is the text that it was built on, and what is new there is told by name.

    edition3.py                    compares
    edition3.py --write            writes edition3.txt anew

edition3.txt has digest, length and path of every file of ../../E3. Lean compares the definitions of edition 3 here with those of ../../E3
(`LoomE4/Edition3/Real.lean`). It can't see that ../../E3 itself was changed, since this folder reads it and would follow. This check does.

A file is *read* if a `borrow` here names it, if a module here imports it, by whatever way, or if it is one of `TOOLS`. The check finds that
out anew each time. A file that is read must be the pinned one, byte for byte; only the lists of documents (`GROW`) may be longer than they
were, with the old part unchanged. If it is another, exit 1: read here what follows from it, then write the new digests, with the reason.
Everything else in ../../E3 may change and grow. The check says what did, file by file, and exits 0. Nothing is passed over in silence.
Which theorems of edition 3 have no counterpart here is said by checks/Beside.lean."""
import hashlib, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOP, PIN = HERE.parent, HERE / "edition3.txt"
E3 = TOP.parent / "E3"
MADE = {".lake", "__pycache__"}                                  # made by a build, not text
GROW = {"checks/starts.jsonl", "checks/expected.jsonl", "checks/programs.jsonl"}
TOOLS = GROW | {"checks/build.py", "checks/compare.py", "checks/quotes.py", "lakefile.toml", "lake-manifest.json", "lean-toolchain"}
lean = lambda folder, name: folder / (name.replace(".", "/") + ".lean")


def is_read():
    """The files of ../../E3 that this folder reads."""
    borrowed, todo, out = re.compile(r'^borrow (?:definitions )?"E3/([^"]+)"', re.M), [], set(TOOLS)
    imports = lambda text: re.findall(r"^(?:public |meta )*import (?:all )?(LoomE3[\w.]*)", text, re.M)
    for file in [*TOP.glob("*.lean"), *TOP.glob("LoomE4/**/*.lean")]:
        text = file.read_text(encoding="utf-8")
        out |= set(borrowed.findall(text))
        todo += imports(text)
    while todo:
        path = lean(E3, todo.pop())
        name = path.relative_to(E3).as_posix()
        if name not in seen:
            out.add(name)
            seen.add(name)
            todo += imports(path.read_text(encoding="utf-8")) if path.is_file() else []
    return out


seen = set()
sys.stdout.reconfigure(encoding="utf-8")
sha = lambda b: hashlib.sha256(b).hexdigest()
now = {p.relative_to(E3).as_posix(): p.read_bytes() for p in E3.rglob("*") if p.is_file() and not MADE & set(p.relative_to(E3).parts)}
if "--write" in sys.argv:
    PIN.write_bytes("".join(f"{sha(b)} {len(b)} {n}\n" for n, b in sorted(now.items())).encode("utf-8"))
old = {n: (d, int(size)) for d, size, n in (l.split(" ", 2) for l in PIN.read_text(encoding="utf-8").splitlines())}
read, faults, told = is_read(), [], []
for n in sorted(read | old.keys() | now.keys()):
    same = n in old and n in now and (sha(now[n]), len(now[n])) == old[n]
    longer = n in GROW and n in old and n in now and len(now[n]) > old[n][1] and sha(now[n][:old[n][1]]) == old[n][0]
    if same:
        continue
    if longer:
        told.append(f"longer than it was, the old part unchanged: {n}")
    elif n in read:
        faults.append(f"  {n} is read here and " + ("isn't there" if n not in now else "isn't pinned" if n not in old else "is another file than the pinned one"))
    elif n not in old:
        ours = n.replace("LoomE3", "LoomE4")
        told.append(f"new, not read here{'' if not n.startswith('LoomE3/') or (TOP / ours).is_file() else ', without a counterpart ' + ours}: {n}")
    else:
        told.append(f"{'changed' if n in now else 'gone'}, not read here: {n}")
bare = sorted(n for n in now if n.startswith("LoomE3/") and not (TOP / n.replace("LoomE3", "LoomE4")).is_file())
print("\n".join(faults), end="\n" if faults else "")
print(f"edition 3: {len(now)} files, {len(read)} of them read here, " + (f"{len(faults)} not as pinned" if faults else "all of these the pinned ones"))
print("not read here, so free to change: " + ", ".join(sorted(now.keys() - read)))
print("Lean files without a counterpart here: " + (", ".join(bare) or "none"))
print("since checks/edition3.txt was written: " + ("nothing is new" if not told else ""))
print("\n".join("  " + t for t in told), end="\n" if told else "")
sys.exit(1 if faults or len(read) < 20 else 0)
