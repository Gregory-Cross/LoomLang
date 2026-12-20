"""Static author checks; input is a LoomLang checkout containing the pinned commit."""
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

root = Path(sys.argv[1]).resolve()
delivery = Path(__file__).resolve().parent
bind = json.loads((delivery / "PATCH_BINDINGS.json").read_bytes())
pin = "e0ab48a8f18b6a277d2e8451e4d0d7a22f101904"
assert bind["commit"] == pin
assert subprocess.check_output(["git", "rev-parse", f"{pin}^{{commit}}"], cwd=root).decode().strip() == pin

def blob(path):
    return subprocess.check_output(["git", "show", f"{pin}:{path}"], cwd=root)

def contents(path):
    return blob(path).decode("utf-8")

def attest(data, meta):
    assert not data.startswith(b"\xef\xbb\xbf") and b"\r" not in data and data.endswith(b"\n")
    data.decode("utf-8")
    assert len(data) == meta["bytes"] and hashlib.sha256(data).hexdigest() == meta["sha256"]

assert {row["path"] for row in bind["files"]} == {
    "README.md", "docs/about/DESIGN-EXPLAINED.md", "docs/about/WHERE-TO-PICK-UP.md", "docs/about/IDEAS.md"
}
start = "docs/about/WHERE-TO-PICK-UP.md"
intro = "docs/about/DESIGN-EXPLAINED.md"
ideas = "docs/about/IDEAS.md"
reference = "reference/ocaml/"
m1 = contents("compiler/m1/OPEN-ITEM.md")
m2 = contents("compiler/m2/OPEN-ITEM.md")
guide = contents(reference + "README.md")
contract = contents(reference + "PROGRAM-INPUT.md")
registry = contents(reference + "run.py").split("SUITES = {", 1)[1].split("\n}", 1)[0]
design = contents("docs/design/DESIGN.md")

assert all(x in m1 for x in ("Development", "### Non-claims", "Production-child internals remain unobserved"))
assert all(x in contents(start) for x in ("PARTIAL closure for one bound edition", "Production 076 remains **UNRESOLVED**", "ten recorded reader checks are met"))
assert "recorded structures are met" in contents(intro)
print("F1 pin already corrected: no new continuation assignment and production 076 preserved")
assert "author evidence only" in contents(start) and "Its 16 extra author controls are separate" in contents(start)
assert "other batches are not in" not in contents(start).lower()
assert '"b13": (b13_arguments, 72)' in registry and '"b13-author": (b13_author_arguments, 32)' in registry
assert '`a2-pair`' in contract and '"a2-pair"' not in registry
print("F3 factual inventory contrast: I5 already isolated; a2-pair is a profile not a suite")
assert '"b8": (program_arguments("b8-program-starts.json"), 102)' in registry
assert len(json.loads(blob(reference + "b8-program-starts.json"))) == 51
assert "| `b8` | 51 | 102 | program | ordinary, linked-exact |" in guide
print("F4 pin already corrected: 51 fixed B8 starts, 102 scheduled runs; no replay claim")
assert "with no open bug" in contents("AGENTS.md")
assert all(x in m2 for x in ("A-1a: metered Add and Sub", "A-1b: ordinary calls and let", "This is the owner's exception", "20 of 20 launches, on the launcher's own schedule, now get a cleanup verdict", "M1's row 076 stays UNRESOLVED", "earn no compiled credit"))
assert "a facet is a separately usable view" in design and "not a part that can be changed alone" in design

with tempfile.TemporaryDirectory(prefix="loom-0093-") as t:
    replay = Path(t)
    for row in bind["files"]:
        dest = replay / row["path"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        pre = blob(row["path"])
        attest(pre, row["preimage"])
        dest.write_bytes(pre)
    # Reproduce the three still-patchable documentation gaps before changing text.
    assert all("found no open fault" in contents(p) and "compiler/m2/OPEN-ITEM.md" not in contents(p) for p in ("README.md", intro))
    assert "#suites" not in contents(start) and "#tuple-inputs-and-tuple-operations" not in contents(start)
    assert "each can change without the others" in contents(ideas)
    print("F2, F3 navigation, F5: reproduced against pinned preimages")
    for args in (("--check",), ("--whitespace=error",)):
        subprocess.run(["git", "apply", *args, str(delivery / "FORWARD.patch")], cwd=replay, check=True)

    def doc(path):
        return (replay / path).read_text(encoding="utf-8")

    for row in bind["files"]:
        actual = (replay / row["path"]).read_bytes()
        attest(actual, row["postimage"])
        assert actual == (delivery / row["postimage"]["path"]).read_bytes()
    assert {str(p.relative_to(replay)) for p in replay.rglob("*") if p.is_file()} == {row["path"] for row in bind["files"]}

    # Check all new relative Markdown links, including their destination heading at the pin.
    def slug(text):
        return re.sub(r"[^\w\s-]", "", text.lower()).replace(" ", "-")

    links = re.compile(r"\]\(([^\s()]+)\)")
    count = 0
    for row in bind["files"]:
        path = row["path"]
        for link in set(links.findall(doc(path))) - set(links.findall(contents(path))):
            target, _, anchor = link.partition("#")
            assert ":" not in target and target, link
            target = (replay / path).parent.joinpath(target).resolve().relative_to(replay)
            target_text = contents(target.as_posix())
            if anchor:
                headings = re.findall(r"^#+ (.+)$", target_text, re.M)
                assert anchor in {slug(h) for h in headings}, (link, anchor)
            count += 1
    assert count == 6
    print(f"All {count} new relative links/anchors resolve in pinned files")

    assert "Both exited at PARTIAL" in doc("README.md") and "A-1a exited with the launcher finding F5 open; A-1b records its repair" in doc("README.md")
    assert "The older G2 nonpasses and unresolved production row 076 remain visible" in doc(intro)
    assert "A-1b measurement gives no compiled A-1c credit" in doc(intro)
    assert "These exits do not qualify full acceptance, real-workload safety, capacity or protection." in doc(intro)
    assert "Neither list is a claim of independent review or whole-batch conformance" in doc(start)
    assert "Its 16 extra author controls are separate" in doc(start)
    assert "five facets" in doc(ideas) and "each can change without the others" not in doc(ideas)
    assert "In the proposed account" in doc(ideas) and "can add entries to the artefact's manifest" in doc(ideas)
    print("F2, F3 navigation, F5: targeted scope checks pass after forward patch")


    # Re-run the four original negative premises from the 0081 review.
    # Each changes only one assertion's supporting sentence.
    detectors = (
        (intro, "At A-1a's exit the owner explicitly left F5, a launcher cleanup finding, open; A-1b records its repair.",
         "At A-1a's exit the launcher cleanup finding F5 was closed.",
         "F5 incorrectly closed at A-1a"),
        (intro, "the A-1b measurement gives no compiled A-1c credit",
         "the A-1b measurement gives compiled A-1c credit", "compiled A-1c falsely credited"),
        (start, "which is not a separate suite", "which is a separate suite",
         "reader profile falsely made a suite"),
        (ideas, "it can add entries to the artefact's manifest", "it cannot add entries to the artefact's manifest",
         "extra representation dependencies denied"),
    )
    for path, required, replacement, label in detectors:
        positive = doc(path)
        assert positive.count(required) == 1 and required not in contents(path)
        planted = positive.replace(required, replacement, 1)
        assert required not in planted and replacement in planted
        print("negative refused:", label)

    d07 = [line for line in contents(start).splitlines() if line.startswith("The compiler choice is settled for now.")]
    assert len(d07) == 1 and d07[0] in doc(start).splitlines()
    assert "GCC 16.2.0" in d07[0] and "does not establish qualification" in d07[0]
    assert "if a milestone needs another compiler or version" in d07[0]
    assert "**The C compiler and its version**" not in doc(start)
    d07_links = links.findall(d07[0])
    assert len(d07_links) == 2
    for link in d07_links:
        target = (replay / start).parent.joinpath(link).resolve().relative_to(replay)
        assert contents(target.as_posix())
    assert re.search(r"(?m)^\*\*.*GCC 16\.2\.0", contents("docs/design/DECISIONS.md")) or (
        "GCC 16.2.0" in design and "GCC 16.2.0" in contents("docs/design/DECISIONS.md"))
    print("D07 paragraph and both destinations preserved, provisional choice only")
    
    for args in (("--check",), ("--whitespace=error",)):
        subprocess.run(["git", "apply", *args, str(delivery / "REVERSE.patch")], cwd=replay, check=True)
    for row in bind["files"]:
        actual = (replay / row["path"]).read_bytes()
        assert actual == blob(row["path"])
        attest(actual, row["preimage"])
    print("Forward produces all four bound postimages; reverse restores four pinned preimages byte for byte")
