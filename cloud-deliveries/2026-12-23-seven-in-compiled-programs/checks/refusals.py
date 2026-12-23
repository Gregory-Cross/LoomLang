"""Who takes a program of a4-pair, and who takes its offer?   python3 -B refusals.py OLD   (OLD: the repository before the patches)
1 the old writer refuses the seven names under a4-pair; 2 the new writer refuses the seven names under every older profile, in both spellings; 3 an image of an older
edition, printed by the old and by the new writer, refuses an a4-pair offer, whatever its digest says, and prints nothing; 4 an image of a4-pair refuses
the offers of the older profiles, and changed ones of its own; 5 each of the images still runs its own offer (else a rig that refuses all would pass)."""
import collections, json, subprocess, sys
import rig, edges
OLD = sys.argv[1]
SEVEN = ("mul", "divmod", "shl", "shr", "and", "or", "xor")
count, bad = collections.Counter(), []


def tell(what, ok, more=""):
    count[what] += 1
    if not ok:
        bad.append((what, more))


def program(profile, op="add", spelled="prim"):
    d = json.loads(json.dumps(edges.start(5, 3, 0, 1000, 100, op)))
    d["context"]["descriptors"]["profile"] = profile
    s = d["program"]["definitions"]["d"]["sites"]
    if profile.startswith("a2") or spelled != "prim":
        s["s"] = [op, "a", "b"]
    if profile.startswith("a2"):
        d["pool"] = {k: v for k, v in d["pool"].items() if type(v) is int}; d["declarations"] = {}; del d["builtin_pool"]
    if profile.startswith(("b", "a1")):
        d.update(declarations={}, pool={k: v for k, v in d["pool"].items() if type(v) is int}); del d["builtin_pool"]
        d["context"]["export"] = "b"
        if profile in ("b13-pair", "a1-add-pair"):
            d.update(reading="metered", fixture_key="E4/%s@%s" % (d["start"], rig.a1_emit.edition()), statement=None)
            del d["statement"]
    return d


def writer(tree, d):
    code = "import sys;sys.path.insert(0,sys.argv[1]+'/compiler/m2/machine');import a1_bundle\na1_bundle.bundle(sys.stdin.buffer.read(),'production',None,0)"
    p = subprocess.run([sys.executable, "-B", "-c", code, tree], input=rig.raw(d), capture_output=True)
    return p.returncode, p.stderr.decode().strip().splitlines()[-1:] or [""]


for op in ("add", *SEVEN):
    code, why = writer(OLD, program("a4-pair", op))
    if op != "add":
        tell("1 old writer, a4-pair with one of the seven: refused", code != 0, why)
    else:  # an unknown name was always a profile of edition 1. Its image has one line, the report that the profile is unknown
        tell("1 old writer, a4-pair with a sum: an image of edition 1", code == 0, why)
OLDER = ("a2-pair", "a3a-pair", "a3b-pair")
for profile in OLDER + ("a2-tuple-pair", "b2-pair", "b3-pair", "b13-pair", "a1-add-pair"):
    for op in SEVEN:
        for spelled in ("prim", "bare"):
            try:
                rig.image(rig.raw(program(profile, op, spelled)), "production")
                tell("2 new writer, older profile: refused", False, (profile, op, spelled))
            except (ValueError, KeyError, TypeError) as why:
                tell("2 new writer, older profile: refused", True)
mine = {op: rig.raw(program("a4-pair", op)) for op in ("add", *SEVEN)}
for profile in OLDER:
    data = rig.raw(program(profile))
    for mode in rig.MODES:
        image = rig.image(data, mode)
        for o in rig.OBSERVERS:
            own = rig.a1_emit.prepare(data, o)[1]
            got = rig.run(image, own)
            tell("5 an older image runs its own offer", got[0] == 0 and b'"result"' in got[1], got)
            digest = json.loads(own)["subject"]
            for op, raw in mine.items():
                offer = rig.a1_emit.prepare(raw, o)[1]
                for wire in (offer, offer.replace(json.loads(offer)["subject"].encode(), digest.encode())):
                    got = rig.run(image, wire)
                    tell("3 an older image, an offer of a4-pair: exit 2, no line", got[0] == 2 and not got[1], (profile, op, got))
for op, raw in mine.items():
    for mode in rig.MODES:
        image = rig.image(raw, mode)
        for o in rig.OBSERVERS:
            own = rig.a1_emit.prepare(raw, o)[1]
            got = rig.run(image, own)
            tell("5 an image of a4-pair runs its own offer", got[0] == 0 and b'"result"' in got[1], got)
            digest = json.loads(own)["subject"].encode()
            wrong = [own.replace(b"a4-pair", p.encode()) for p in ("a3b-pair", "a3a-pair", "a2-pair", "b8-pair", "a4", "a4-pair-")]
            for p in OLDER:
                old = rig.a1_emit.prepare(rig.raw(program(p)), o)[1]
                wrong += [old, old.replace(json.loads(old)["subject"].encode(), digest)]
            wrong += [own.replace(digest, b"0" * 64), own.replace(b'"W":1000', b'"W":01000'), own.replace(b'"C":100', b'"C":-1'), own.replace(b'"K0"', b'"K1"')]
            for wire in wrong:
                assert wire != own
                got = rig.run(image, wire)
                tell("4 an image of a4-pair, another offer: exit 2, no line", got[0] == 2 and not got[1], (op, wire[:80], got))
for k, n in sorted(count.items()):
    print(f"{n:5} {k}")
print("WRONG:", len(bad), *bad[:3], sep="\n")
