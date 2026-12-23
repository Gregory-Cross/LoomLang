"""The smallest document we have for each kind of difference: writes smallest/*.json and says what each side does with it (ordinary, production).
LOOM_M2 may name a repaired copy of compiler/m2."""
import copy, json
from pathlib import Path
import campaign1 as C, documents as D, rig
B2 = {"batch": "B", "start": "S", "context": {"admission": "", "admission_map": "", "build": "", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "b2-pair"}, "export": "b", "program": "P",
      "schedule": "no-external-interruption", "scope": "serial-root"}, "pool": {"v": 1}, "admissions": {"h": "v"}, "offered": ["h"], "grant": {"W": 2, "C": 0}, "declarations": {}, "selection": ["d", "n", 1],
      "program": {"entry": "d", "definitions": {"d": {"parameters": ["p"], "root": "n", "sites": {"n": ["local", "d.p"]}}}}}
M = dict(copy.deepcopy(B2), fixture_key="B/S@e", reading="metered", statement=None); M["context"]["descriptors"]["profile"] = "b13-pair"
CALLS = copy.deepcopy(M); CALLS["program"]["definitions"]["f"] = {"parameters": ["p"], "root": "n", "sites": {"n": ["local", "f.p"]}}
TWO = dict(copy.deepcopy(M)); TWO["context"]["descriptors"]["profile"] = "b3-pair"; TWO["program"]["definitions"]["f"] = {"parameters": ["p", "q"], "root": "n", "sites": {"n": ["local", "f.p"]}}


def case(name, d, old=None, new=None):
    b = rig.raw(d)
    if old:
        assert b.count(old) == 1, name
        b = b.replace(old, new)
    ref = C.evaluator(b, C.key_of(D.tree(json.loads(b)), d), "ordinary")
    made, no = C.attempt(lambda: rig.run(rig.image(b, "production"), rig.a1_emit.prepare(b, "ordinary")[1]))
    Path("smallest").mkdir(exist_ok=True); Path("smallest", name + ".json").write_bytes(b)
    print(name, "| evaluator exit", ref[0], ref[2].decode().strip()[:110], "| compiler", no or "makes a program", "" if no else "| program exit %s, %d lines" % (made[0], made[1].count(b"\n")))


if __name__ == "__main__":
    case("0-healthy-b2", B2); case("0-healthy-b13", M); case("0-healthy-b13-two-definitions", CALLS)
    case("1-escape", B2, b'"program":"P"', b'"program":"\\u0050"')
    case("1-escape-in-the-program", B2, b'"entry":"d"', b'"entry":"\\u0064"')
    case("2-minus-zero", B2, b'"C":0', b'"C":-0')
    case("3-program-member", B2, b'"entry":"d"', b'"x":1,"entry":"d"')
    case("3-definition-member", B2, b'"root":"n"', b'"root":"n","x":1')
    case("3-definition-member-two-definitions", CALLS, b'"root":"n","sites":{"n":["local","f.p"]}', b'"root":"n","x":1,"sites":{"n":["local","f.p"]}')
    case("4-parameters-as-text", B2, b'"parameters":["p"]', b'"parameters":"p"')
    case("5-fixture-key-of-another-start", M, b"B/S@e", b"B/T@e")
    case("5-fixture-key-without-edition", M, b"B/S@e", b"B/S")
    case("6-reading-with-two-parameters", TWO)
