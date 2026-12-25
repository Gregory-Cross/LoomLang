#!/usr/bin/env python3
"""Check 5: under the theorems nothing has changed unseen. In this folder, or in one beside it that is named after the shelf:

    python3 -B ../E3/checks/fingerprints.py            builds, and compares with checks/fingerprints.txt; exit 1 if a theorem moved
    python3 -B ../E3/checks/fingerprints.py --write    builds, and writes that list anew: after somebody has read what moved

A fingerprint is a SHA-256 over a theorem's statement and every definition under it, down to Lean's core (Fingerprint.lean). An emptied
definition moves it, a new proof doesn't. An axiom that isn't one of Lean's three ends the check. A number says that something changed, not whether the new meaning is right. The list has the theorems
that checks/Audit.lean names, and may have more: write the name on a line of its own, then --write. The first line names the Lean it was made with."""
import hashlib, json, os, re, subprocess, sys
from pathlib import Path

TOOL = Path(__file__).resolve().parent / "Fingerprint.lean"
LIST = Path("checks/fingerprints.txt")


def lake(*args):
    p = subprocess.run(["lake", *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE, env={**os.environ, "LEAN_NUM_THREADS": "1"})
    if p.returncode:
        sys.exit("fingerprints: error: " + (p.stderr + p.stdout).decode("utf-8", "replace").strip()[-1500:])
    return p.stdout.decode("utf-8")


def closures(modules, names):
    """For each theorem all that is under it, by code; the digest of each declaration; the names of the repository's own."""
    lake("build", *modules)
    digest, under, own, code = {}, {}, {}, {}
    *lines, count = lake("env", "lean", "-s65536", "--run", str(TOOL), ",".join(modules), *names).split("\n")[:-1]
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
    return found, digest, own, code, count


def fingerprint(root, keys, digest):
    h = hashlib.sha256(b"loom-theorem-deps-v1\0")
    for key in [root, *sorted(keys)]:
        raw = key.encode("utf-8")
        h.update(b"%d:" % len(raw) + raw + digest[key])
    return h.hexdigest()


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    module = next(Path(".").glob("Shelf*.lean"), Path("LoomE3.lean")).stem
    lean = Path("lean-toolchain").read_text(encoding="utf-8").strip()
    first, *rows = LIST.read_text(encoding="utf-8").splitlines()
    kept = {name: (*digest, "")[0] for name, *digest in map(str.split, rows)}
    audit = Path("checks/Audit.lean").read_text(encoding="utf-8")
    named = re.findall(r"`([\w.]+)", re.search(r"def named : List Name := \[(.*?)\]", audit, re.S)[1])
    names = sorted({*kept, *named})
    modules = [module, *re.findall(rf"(?m)^import ({module}\.\S+)", audit)]      # a file that the audit reads beside the folder's main one
    found, digest, own, code, count = closures(modules, names)
    now = {name: fingerprint(code[name], found[name], digest) for name in names}
    if "--write" in sys.argv[1:]:
        LIST.write_bytes("".join(x + "\n" for x in [lean, *(f"{n} {now[n]}" for n in names)]).encode("utf-8"))
    elif first != lean:
        print(f"fingerprints: the list was made with {first}, this is {lean}")
        return 1
    moved = [n for n in names if kept.get(n) != now[n]]
    for n in moved:
        print(f"moved: {n}" if kept.get(n) else f"new: {n}")
    still = set().union(*(found[n] for n in names if n not in moved))
    suspects = {own[k] for n in moved for k in found[n] if k in own and k not in still and own[k] not in moved}
    if moved:
        print(f"Read: a statement of these, or something among the {len(suspects)} definitions that no other theorem of the list rests on: " + ", ".join(sorted(suspects)))
    print(f"fingerprints: {len(names)} theorems, {len(moved)} moved or new; none of the {count} theorems here rests on more than Lean's three axioms" + (", list written" if "--write" in sys.argv[1:] else ""))
    return int(bool(moved) and "--write" not in sys.argv[1:])


if __name__ == "__main__":
    sys.exit(main())
