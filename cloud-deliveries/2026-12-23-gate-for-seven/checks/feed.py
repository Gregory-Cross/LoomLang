"""Streams through the comparer of a tree, on Linux. The comparer's own Session, compare_rows and Ending run; only the two processes and the
launcher are missing.  TREE: whose stream_compare.py.  EV: the evaluator that makes the records."""
import collections, json, os, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode = True
TREE, EV = Path(os.environ["TREE"]), os.environ["EV"]
M2 = TREE / "compiler/m2"
sys.path[:0] = [str(M2 / "development"), str(M2 / "machine"), str(M2)]
import a1_compare, a1_emit
import stream_compare as S
S.stop_record, S.envelopes, S.subject_cut, S.DEPTH, S.E3_PROFILES = a1_compare.stop_record, a1_compare.envelopes, a1_compare.subject_cut, a1_emit.DEPTH, a1_emit.E3_PROFILES
S.CONTEXT = .2
OBSERVERS = ("ordinary", "linked-exact")


def evaluated(raw, observer, timeout=60):
    """(exit, stdout, stderr) of the evaluator for the start's own bytes"""
    d = json.loads(raw)
    key = d.get("fixture_key", d["batch"] + "/" + d["start"]) + ("/" + d["reading"] if "reading" in d else "")
    try:
        p = subprocess.run([EV, key, observer, "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return "time", b"", b""
    return p.returncode, p.stdout, p.stderr


def compared(start, observer, left, right=None):
    """What the comparer says of two whole outputs: 'equal', or its reason. Both sides ended normally."""
    right = left if right is None else right
    s = S.Session(30, 1 << 30, 1 << 26)
    for side, out in enumerate((left, right)):
        s.queues[side].maxsize = 0
        for at in range(0, len(out), S.BLOCK):
            s.queues[side].put(out[at:at + S.BLOCK])
        s.queues[side].put(b"")
    result = dict(first=None)
    try:
        ending = S.Ending(json.loads(start, parse_int=str), observer)
        if S.compare_rows(s, result, ending, lambda side: True):
            return "equal"
        first = result["first"]
        return "differ: " + first["kind"] + ("" if first["image_guard"] is None else ", guard " + str(first["image_guard"]))
    except S.End as end:
        return str(end)


def starts_of(tree, profiles):
    """Every start document of these profiles in the JSON files of a tree: {bytes: where}"""
    found = {}

    def look(value, where):
        if type(value) is dict:
            profile = value.get("context")
            for name in ("descriptors", "profile"):
                profile = profile.get(name) if type(profile) is dict else None
            if type(profile) is str and "program" in value and profile in profiles:
                found.setdefault(a1_emit.written(value), where)
                return
            for k, v in value.items():
                look(v, where)
        elif type(value) is list:
            for v in value:
                look(v, where)
        elif type(value) is str and '"program"' in value and value[:1] == "{":
            try:
                look(json.loads(value), where)
            except ValueError:
                pass
    for path in sorted([*(tree / "compiler/m2").rglob("*.json"), *(tree / "reference/ocaml").glob("*.json")]):
        if "streams" in path.parts:
            continue
        try:
            look(json.loads(path.read_bytes()), str(path.relative_to(tree)))
        except (ValueError, RecursionError):
            pass
    return found
