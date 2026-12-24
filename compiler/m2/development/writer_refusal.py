"""The writer refuses a malformed document in words and never by a crash. No build, no image.
Run: python -B compiler/m2/development/writer_refusal.py

Each case changes one place of a sound start. It has the words of `emit` and of `prepare`, or None where the document still goes out.
Those are here too: a missing member of the grant is a ground, which the image reports, and some faults of a document are for the image
to refuse, since frozen rows and the sets have such documents with its words."""

import copy
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "machine"))
import a1_bundle
import a1_emit

GONE = object()  # in place of a value: the member goes
LATER = sorted(a1_emit.E3_PROFILES)
PROFILES = {"E1": ["b3-pair"], "E2": ["a2-pair"], "later": LATER}
f = lambda **parts: dict(dict(parameters=["q"], root="a", sites=dict(a=["literal", "x"])), **parts)
site = lambda *parts: f(sites=dict(a=list(parts), b=["literal", "x"], c=["literal", "x"]))
ruled = lambda rules: dict(parameters=["q"], rules=rules, sites=dict(a=["literal", "x"]))


def sound(profile, metered=False):
    name = a1_emit.edition_name(profile)
    d = dict(batch="X", start="S", pool=dict(x=5), admissions=dict(h="x"), offered=["h"], grant=dict(W=1000, C=1000), declarations={}, selection=["d", "r", 1],
             context=dict(admission="A", admission_map="M", build="B", program="P", export="b", scope="serial-root", schedule="no-external-interruption",
                          descriptors=dict(canonical="K0", hash="H0", profile=profile)),
             program=dict(entry="d", definitions=dict(d=dict(parameters=["p"], root="r", sites=dict(r=["local", "d.p"])), f=f())))
    return dict(d, builtin_pool=[]) if name not in ("E1", "E2") else dict(d, reading="metered") if metered else d


def changed(d, path, value):
    d = at = copy.deepcopy(d)
    *way, last = path.split("/")
    for part in way:
        at = at[part]
    if value is GONE:
        del at[last]
    else:
        at[last] = value
    return d


# Where, the new value, the words of `emit`, those of `prepare` if they are others. {e} is the edition.
PROFILE = "no profile in the descriptors of a context"
F, ROOT, SITES = "program/definitions/f", "program/definitions/f/root", "program/definitions/f/sites"
EVERY = [  # of all editions
    ("context", GONE, PROFILE), ("context", "C", PROFILE), ("context/descriptors", GONE, PROFILE), ("context/descriptors", ["K0"], PROFILE),
    ("context/descriptors/profile", GONE, PROFILE), ("context/descriptors/profile", ["a"], PROFILE), ("context/descriptors/profile", None, PROFILE)]
OLD = [  # of E1 and of E2
    ("program", "P", "{e} program"), ("program/entry", GONE, "{e} program"), ("program/definitions", GONE, "{e} program"), ("program/definitions", [], "{e} program"),
    (F, 5, "{e} program"), (F + "/parameters", GONE, "{e} program"), (F + "/sites", GONE, "{e} program"), (F + "/sites", [["a", ["literal", "x"]]], "{e} program")]
ENVELOPE = [  # of E2 and later
    ("context/schedule", GONE, "{e} context"), ("context/export", GONE, "{e} context"), ("context/scope", GONE, "{e} context"),
    *(("context/" + k, GONE, "Subject context") for k in ("program", "build", "admission", "admission_map")),
    ("admissions", [], "Subject pool and admissions"), ("batch", 5, None, "{e} batch and start"), ("start", None, None, "{e} batch and start")]
CASES = {
    "E1": EVERY + OLD + [
        ("program", GONE, "E1 program"),
        ("pool", GONE, None, "E1 members"), ("pool", ["x"], None, "E1 members"), ("batch", GONE, None, "E1 members"), ("start", 5, None, "E1 members"),
        ("reading", 5, "reading", "E1 members"), ("fixture_key", None, None, "E1 members"), ("declarations", GONE, None, "declarations"),
        (F, site(), "Read form", "E1 f.a: no form"), (SITES + "/a", 5, "Read form", "E1 f.a: no form"),
        (SITES + "/a", ["literal"], "Read form", "E1 f.a: a literal without an entry"),
        (SITES + "/a", ["literal", ["x"]], "Read leaf", "E1 f.a: a literal without an entry"), (ROOT, GONE, "Read child", None)],
    "E2": EVERY + OLD + ENVELOPE + [
        ("pool", ["x"], "Subject pool and admissions"), (ROOT, GONE, "Read child", "Subject root or list of rules"),
        (F + "/parameters", 5, "Read zero arity outside A-1", "Subject definition"),
        (SITES + "/a", 5, "Read form", "Subject site kind"), (SITES + "/a", ["tuple"], "Read form", "Subject list of child sites")],
    "later": EVERY + ENVELOPE + [
        ("program", "P", "E3 members of the program", "Subject program"), ("program/entry", GONE, "E3 members of the program", "Subject program"),
        ("program/entry", ["d"], "E3 entry with one body", "Subject program"), ("program/definitions", [], "E3 definitions", "Subject program"),
        ("pool", ["x"], "E3 pool", "Subject pool and admissions"),
        (F, "f", "E3 definitions", "Subject definition"), (F, f(parameters=5), "E3 f: names", "Subject definition"),
        (F + "/parameters", GONE, "E3 f: members of a definition", "Subject definition"), (F + "/sites", [["a", ["literal", "x"]]], "E3 f: names", "Subject definition"),
        (ROOT, GONE, "E3 f: members of a definition", "Subject root or list of rules"), (ROOT, ["a"], "E3 f: root", "Subject child"),
        (F, ruled(5), "Choice form of a rule", "Subject root or list of rules"), (F, ruled([5]), "Choice form of a rule", "Subject root or list of rules"),
        (F, ruled([dict(body="a")]), "Choice form of a rule", "Subject root or list of rules"),
        *((F, ruled([rule]), "Choice form of a rule", "Subject root or list of rules") for rule in (dict(patterns=[["var", "v"]]), dict(patterns=[["var", "v"]], body="a", more=0))),
        (F, ruled([dict(patterns=5, body="a")]), "Choice form of a rule", "Subject root or list of rules"),
        *((F, ruled([dict(patterns=[p], body="a")]), "Choice form of a pattern", "Subject pattern") for p in (5, [], ["con", "truth", 0, 5], ["var"])),
        *((SITES + "/a", item, "E3 f.a: unknown form", "Subject site kind") for item in (5, [], [["literal"], "x"])),
        *((F, site(*item), "E3 f.a: parts", "Subject " + words) for item, words in (
            (["local"], "binder of a local"), (["literal"], "label of a literal"), (["literal", ["x"]], "label of a literal"), (["let", "b"], "two children of a let"),
            (["tuple"], "list of child sites"), (["tuple", 5], "list of child sites"), (["tuple", [["b"]]], "child"), (["call", "d"], "list of child sites"),
            (["call", ["d"], ["b", "c"]], "call target"), (["prim", "add", 5], "list of child sites"), (["prim", ["add"], ["b", "c"]], "primitive"),
            (["prim", "add", ["b", ["c"]]], "child"), (["case", "truth"], "case"), (["case_of", "b", "truth", []], "analysis"),
            (["case_of", "b", "truth", 5, "c"], "analysis"), (["case_of", "b", "truth", [5], "c"], "analysis"), (["case_of", "b", "truth", [[0]], "c"], "analysis")))]}
# What still goes out, for the image to report or to refuse.
PASSED_ON = [("grant", dict(W=5)), ("grant", {}), ("admissions", {}), ("selection", ["d", "r"]), ("pool/y", ["natural", 2, "10"]), ("context/schedule", dict(selection=["d", "r"], after="x", cause=5))]
# The documents of the set of E4 that crashed the writer, by their names there without "refuses-".
KNOWN = {
    "a-program-as-text": ("program", "P"), "sites-as-list": ("program/definitions/d/sites", [["r", ["local", "d.p"]]]),
    "an-empty-site-form": ("program/definitions/d/sites", dict(a=["local", "d.p"], b=[], r=["let", "a", "b"])), "no-build": ("context/build", GONE),
    "no-entry": ("program/entry", GONE), "no-parameters": (F + "/parameters", GONE), "no-patterns": (F, ruled([dict(body="a")])),
    "no-root-no-rules": (F, dict(parameters=["q"], sites={}))}


def said(write, *given):
    """The words of a refusal, None without one. A crash is no refusal, nor is an error of Python's that is a ValueError too."""
    try:
        write(*given)
    except ValueError as why:
        return str(why) if type(why) is ValueError and str(why).strip() else "CRASH " + repr(why)
    except Exception as why:
        return "CRASH " + repr(why)


def main():
    failed, count = [], 0

    def look(name, raw, *wanted):
        nonlocal count
        count += 1
        raw = raw if isinstance(raw, bytes) else a1_emit.written(raw)
        seen = [said(a1_bundle.bundle, raw, "production", None, 0), said(a1_emit.prepare, raw, "ordinary")]
        for step, one, want in zip(("emit", "prepare"), seen, wanted):
            if (not one or one.startswith("CRASH")) if want is ... else one != want:
                failed.append("%s: %s says %r, not %r" % (name, step, one, want))

    for edition, profiles in PROFILES.items():
        for profile in profiles:
            e, good = a1_emit.edition_name(profile), sound(profile)
            look(profile, good, None, None)
            for path, value, *words in CASES[edition]:
                name = "%s, %s, %s" % (profile, path, "gone" if value is GONE else json.dumps(value))
                look(name, changed(good, path, value), *[w and w.format(e=e) for w in (words * 2)[:2]])
            raw = a1_emit.written(good)
            look(profile + ", no UTF-8", raw.replace(b'"X"', b'"\xff"'), *["no UTF-8 at byte %d" % raw.index(b'X"')] * 2)
    for profile in LATER:
        for path, value in PASSED_ON:
            look("%s, %s, %s goes out" % (profile, path, json.dumps(value)), changed(sound(profile), path, value), None, None)
        for name, (path, value) in KNOWN.items():
            look("%s, %s" % (profile, name), changed(sound(profile), path, value), ..., ...)
    # One definition alone is not for calls.py, and a reading is looked at before the definitions are read.
    alone = lambda **parts: changed(sound("b2-pair"), "program/definitions", dict(d=dict(dict(parameters=["p"], root="r", sites=dict(r=["local", "d.p"])), **parts)))
    look("one definition", alone(), None, None)
    raw = alone()
    del raw["program"]["definitions"]["d"]["root"]
    look("one definition, no root", raw, "Read child", None)
    look("one definition, a parameter that is a list", alone(parameters=[["p"]]), "Read identifier", None)
    look("one definition, a site that is a number", alone(sites=dict(r=5)), "Read form", "E1 d.r: no form")
    look("a reading, and parameters that are a number", changed(sound("b13-pair", True), F + "/parameters", 5), "Read unary definition", None)
    look("a list", b"[]\n", PROFILE, PROFILE)
    look("deep", b"[" * 200000, "CAPPED nesting", "CAPPED nesting")
    for line in failed:
        print(line)
    print("writer refusal: %d documents, %d wrong" % (count, len(failed)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
