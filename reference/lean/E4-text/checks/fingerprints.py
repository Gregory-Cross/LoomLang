#!/usr/bin/env python3
"""Has something changed under the main theorems?  In the folder ..:

    python3 -B checks/fingerprints.py            Lean's kernel once more, from nothing; then the fingerprints beside those in fingerprints.txt
    python3 -B checks/fingerprints.py --texts    also the fourteen other texts, one file after another
    python3 -B checks/fingerprints.py [--texts] --write            writes the list anew, after somebody has read what moved
    python3 -B checks/fingerprints.py --under THEOREM              names our definitions under a statement: what one must read to know what it says

Needs a build. First every declaration of the folder and of all files of ours under it goes through Lean's kernel again (../E3/checks/judge.py); what the kernel refuses ends the
check, and so does an axiom that isn't one of Lean's three. A fingerprint is a SHA-256 over a statement and every definition under it, down to Lean's core, as that kernel
holds them. A weakened supposition moves it, another proof doesn't. It says "as on the day when the list was written", not "right"."""
import hashlib, json, re, sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.append(str(Path(__file__).resolve().parents[2] / "E3/checks"))      # the judge is that of ../E3, for all folders of proofs
from judge import Refused, judged

HERE = Path(__file__).resolve().parent.parent
LIST = HERE / "checks/fingerprints.txt"


def closures(lines, names):
    """For each theorem all that is under it, by code; the digest of each declaration; the names of this repository's own; the code of each name."""
    digest, under, own, code = {}, {}, {}, {}
    for line in lines:
        key, name, mine, text, below = json.loads(line)
        digest[key], under[key], code[name] = hashlib.sha256(text.encode("utf-8")).digest(), below, key
        if mine:
            own[key] = name
    found = {}
    for name in names:
        seen, todo = set(), [code[name]]
        while todo:
            key = todo.pop()
            if key not in seen:
                seen.add(key)
                todo += under[key]
        found[name] = seen
    return found, digest, own, code


def fingerprint(root, keys, digest):
    whole = hashlib.sha256(digest[root])
    for key in sorted(keys):
        whole.update(hashlib.sha256(key.encode("utf-8")).digest() + digest[key])
    return whole.hexdigest()


def groups(texts, place):
    """The list, in parts: a module and the theorems that it is asked for. Each part is one run of the judge, so that no run needs the memory of all texts."""
    first, *rows = (place / "checks/fingerprints.txt").read_text(encoding="utf-8").splitlines()
    out = {}
    for row in rows:
        module, name, *print_ = row.split()
        if module == "Text" or texts:
            out.setdefault(module, {})[name] = (*print_, "")[0]
    return first, out


def check(texts=False, write=False, under=None, place=HERE):
    lean = (place / "lean-toolchain").read_text(encoding="utf-8").strip()
    first, parts = groups(texts, place)
    moved, all_, now = [], 0, {}
    # what the list doesn't name, the judge never sees: neither an empty list nor a file that Texts.lean alone imports may pass
    if missing := [m for m in ["Text", *(re.findall(r"(?m)^import (Text\.\S+)", (place / "Texts.lean").read_text(encoding="utf-8")) if texts else [])] if not parts.get(m)]:
        print(f"fingerprints: the list names no theorem of {', '.join(missing)}")
        return False
    if first != lean:
        print(f"fingerprints: the list was made with {first}, here is {lean}")
        moved.append("the version of Lean")
    for module, kept in parts.items():
        try:
            (*lines, count), files = judged([module], list(kept), place)
        except Refused as e:
            print(f"{module}: kernel again: refused. {e}")
            return False
        found, digest, own, code = closures(lines, kept)
        for name in kept:
            now[name] = fingerprint(code[name], found[name], digest)
        if under in kept:
            print(f"under {under}: " + ", ".join(sorted(own[k] for k in found[under] if k in own and own[k] != under)))
        here = [n for n in kept if now[n] != kept[n]]
        moved, all_ = moved + here, all_ + len(kept)
        still = set().union(*(found[n] for n in kept if n not in here))
        if here:
            print(f"moved or new: {', '.join(here)}\n  read these statements, and of the definitions under them those that no other theorem of the list rests on: "
                  + ", ".join(sorted({own[k] for n in here for k in found[n] if k in own and k not in still and own[k] not in here}))[:3000])
        print(f"{module}: kernel again: {files} files passed, from nothing; {count} proofs, on Lean's three axioms at most", flush=True)
    if write:
        rows = [r.split() for r in LIST.read_text(encoding="utf-8").splitlines()[1:]]
        LIST.write_bytes("".join(x + "\n" for x in [lean, *(" ".join((r[0], r[1], now.get(r[1], (*r[2:], "")[0]))).rstrip() for r in rows)]).encode("utf-8"))
    print(f"fingerprints: {all_} theorems, {len(moved)} moved or new" + (", list written" if write else ""))
    return write or not moved


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    sys.exit(0 if check("--texts" in a, "--write" in a, a[a.index("--under") + 1] if "--under" in a else None) else 1)
