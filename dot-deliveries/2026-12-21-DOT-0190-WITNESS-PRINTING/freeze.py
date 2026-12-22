"""Freeze printer.py, its authored stimuli and observed outputs before mutations."""
import argparse
import hashlib
import json
from pathlib import Path

from cases import collect, modes
from printer import Output


ROOT = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def outputs(states):
    for key, state in states.items():
        for mode in modes(state):
            ret = Output(state, mode).stream()
            yield dict(id=key, observer=mode, **ret)
        if key in ("E03", "E04", "E05", "E09"):
            # Only the observer-specific linked ground vanishes in the former
            # three starts. E09 still has missing W (retained as a scope case).
            continue


def jsonl(objects):
    return "".join(json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"
                   for row in objects).encode("utf-8")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    p.add_argument("--verify", action="store_true")
    args = p.parse_args()
    docs, states = collect(args.source)
    contents = {"BASELINE.jsonl": jsonl(outputs(states))}
    for key, value in docs.items():
        contents["proposed/" + key + ".json"] = (json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")
    paths = ["printer.py", "cases.py", "freeze.py", *contents]
    if args.verify:
        for f, b in contents.items():
            if (ROOT / f).read_bytes() != b:
                raise ValueError("freeze bytes changed: " + f)
        exp = (ROOT / "FREEZE.sha256").read_text(encoding="utf-8")
        got = "".join(digest(ROOT / f) + "  " + f + "\n" for f in sorted(paths))
        if exp != got:
            raise ValueError("freeze identities changed")
        print("verified", len(docs), "candidate documents and", len(list(outputs(states))), "modeled observations")
    else:
        if (ROOT / "FREEZE.sha256").exists():
            raise ValueError("never overwrite the freeze")
        for f, b in contents.items():
            (ROOT / f).write_bytes(b)
        (ROOT / "FREEZE.sha256").write_text("".join(digest(ROOT / f) + "  " + f + "\n" for f in sorted(paths)),
                                          encoding="utf-8")
        print("frozen", len(docs), "candidate documents and", len(list(outputs(states))), "modeled observations")


if __name__ == "__main__":
    main()
