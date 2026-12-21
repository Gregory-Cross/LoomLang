"""Construct the fixed fixtures and hand-authored expected byte tapes.

This is an authoring command, not the check. It does not deserialize AG01,
invoke the model, canonicalize an output object, or learn anything from a run.
"""
import hashlib
import json
import resource
from pathlib import Path


ROOT = Path(__file__).resolve().parent
COMMIT = "928720a550f0a51cc93b88a417163b16562f5a94"
PIN = "5b8894baa252169b53590f420b4e339d1ddfba96bb7870c6ae7f578bcbfc184b"
AG01_HASH = "8555d1a8b7bf5e742f7666ff33a6eb8c36bbce06b113486d2c067b84c6150393"
KEY = "B13/AG01@" + PIN
WRONG_KEY = KEY + "!"
SUBJECT = (
    b'{"definitions":{"d0":{"parameters":["p0"],"root":"n0","sites":'
    b'{"n0":["prim","add",["n1","n2"]],"n1":["local","d0.p0"],'
    b'"n2":["literal","v1"]}}},"entry":"d0"}\n'
)
MIB = 1024 * 1024
MAX_FIXTURE = 8192
MAX_MANIFEST = 65536


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def edit(raw, old, new):
    if raw.count(old) != 1:
        raise SystemExit(f"STOP: nonunique fixture edit {old!r}")
    return raw.replace(old, new, 1)


def write_new(name, raw, cap=MAX_FIXTURE):
    if len(raw) > cap:
        raise SystemExit(f"CAPPED: {name}, {len(raw)} > {cap}")
    path = ROOT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        with path.open("rb") as stream:
            if stream.read(cap + 1) != raw:
                raise SystemExit(f"STOP: refusing to replace {name}")
    else:
        with path.open("xb") as stream:
            stream.write(raw)
    return binding(name, raw)


def binding(file, raw):
    return {"file": file, "bytes": len(raw), "sha256": sha(raw)}


def offer_tape(observer, subject, fixture_key, work, reading, unicode):
    # Literal field order independently worked out from AG01 and the envelope.
    # Dynamic fragments are fixed finite ASCII literals or the recorded literal
    # U+00E9; no mapping is serialized to supply any expected result.
    key_fragment = b"" if fixture_key is None else (
        b'"fixture_key":"' + fixture_key.encode("ascii") + b'",'
    )
    reading_fragment = b"" if reading is None else (
        b'"reading":"' + reading.encode("ascii") + b'",'
    )
    unicode_fragment = (
        ',"synthetic_metadata":"café"'.encode("utf-8") if unicode else b""
    )
    return (
        b'{"admissions":{"h0":"v0"},"batch":"B13","context":'
        b'{"admission":"A0","admission_map":"map-AG01","build":"B0",'
        b'"descriptors":{"canonical":"K0","hash":"H0","profile":"a1-add-pair"},'
        b'"export":"b","program":"FZ-AG01","schedule":"no-external-interruption",'
        b'"scope":"serial-root"},"declarations":{},' + key_fragment
        + b'"format":"M2-offer-1","grant":{"C":3,"W":' + work.encode("ascii")
        + b'},"observer":"' + observer.encode("ascii")
        + b'","offered":["h0"],"pool":{"v0":2,"v1":3},' + reading_fragment
        + b'"selection":["d0","n0",1],"start":"AG01","statement":null,"subject":"'
        + sha(subject).encode("ascii") + b'"' + unicode_fragment + b'}\n'
    )


def main():
    cap = resource.getrlimit(resource.RLIMIT_AS)
    if any(x < 0 or x > 1024 * MIB for x in cap):
        raise SystemExit("STOP: run with ulimit -v 1048576")
    with (ROOT / "fixtures/base.json").open("rb") as stream:
        raw = stream.read(MAX_FIXTURE + 1)
    if len(raw) > MAX_FIXTURE:
        raise SystemExit("CAPPED: pinned AG01")
    if len(raw) != 688 or sha(raw) != AG01_HASH or not raw.endswith(b"\n"):
        raise SystemExit("STOP: pinned AG01 bytes do not match")
    def field(extra):
        return edit(raw, b'"statement":null}', b'"statement":null,' + extra + b'}')

    order = b'["n1","n2"]'
    flipped = b'["n2","n1"]'
    pool = b'"pool":{"v0":2,"v1":3}'
    decl = b'"declarations":{}'
    nonempty = b'"declarations":{"d":"not-empty"}'
    key_text = b'"fixture_key":"' + KEY.encode("ascii") + b'"'
    wrong = edit(raw, key_text, b'"fixture_key":"' + WRONG_KEY.encode("ascii") + b'"')
    subject_swap = edit(SUBJECT, order, flipped)
    cases = []

    def source_file(fixture, raw_bytes):
        return write_new(f"fixtures/{fixture}.json", raw_bytes)

    def accept(label, fixture, raw_bytes, *, tape=None, observer="ordinary",
               mixed=False, subject=SUBJECT, fixture_key=KEY, work="32",
               reading="metered", unicode=False):
        assert len(cases) < 36
        source = source_file(fixture, raw_bytes)
        trace = write_new(f"expected/subject-{'base' if subject == SUBJECT else 'swap'}.json",
                          subject)
        offer = write_new(
            f"expected/offer-{tape or label}.json",
            offer_tape(observer, subject, fixture_key, work, reading, unicode),
        )
        metadata_key = fixture_key if fixture_key is not None else "B13/AG01"
        if reading is not None:
            metadata_key = metadata_key + "/" + reading
        cases.append({"id": label, "observer": observer, "mixed": mixed,
                      "source": source, "expect": {
                          "status": "ACCEPT_PREPARE_ONLY",
                          "subject": trace,
                          "offer": offer,
                          "metadata": {
                              "source": source["sha256"], "subject": trace["sha256"],
                              "offer": offer["sha256"], "observer": observer,
                              "descriptor": PIN, "profile": "a1-add-pair",
                              "key": metadata_key,
                          }}})

    def refuse(label, fixture, raw_bytes, line, guard, *, observer="ordinary", mixed=False):
        assert len(cases) < 36
        cases.append({"id": label, "observer": observer, "mixed": mixed,
                      "source": source_file(fixture, raw_bytes),
                      "expect": {"status": "REFUSE_PREPARE",
                                 "first_guard": {"line": line, "label": guard}}})

    accept("base", "base", raw)
    accept("whitespace", "whitespace",
           b" \t" + edit(raw, b'"batch":"B13"', b'"batch" : "B13"')[:-1] + b" \n\n",
           tape="base")
    accept("top-order", "top-order",
           edit(raw, b'"admissions":{"h0":"v0"},"batch":"B13"',
                b'"batch":"B13","admissions":{"h0":"v0"}'), tape="base")
    accept("nested-order", "nested-order",
           edit(raw, pool, b'"pool":{"v1":3,"v0":2}'), tape="base")
    accept("empty-list", "empty-list", edit(raw, decl, b'"declarations":[]'), tape="base")
    accept("linked", "base", raw, observer="linked-exact")
    accept("swap", "swap", edit(raw, order, flipped), subject=subject_swap)
    accept("grant", "grant", edit(raw, b'"W":32', b'"W":31'), work="31")
    accept("reading-value", "reading-value",
           edit(raw, b'"reading":"metered"', b'"reading":"dot-0108-check-only"'),
           reading="dot-0108-check-only")
    accept("reading-absent", "reading-absent", edit(raw, b'"reading":"metered",', b""),
           reading=None)
    accept("unicode-literal", "unicode-literal",
           field('"synthetic_metadata":"café"'.encode("utf-8")), unicode=True)
    accept("unicode-escaped", "unicode-escaped", field(br'"synthetic_metadata":"caf\u00e9"'),
           tape="unicode-literal", unicode=True)
    accept("mixed-good", "base", raw, tape="base", mixed=True)
    accept("wrong-key-unchecked", "wrong-key", wrong, fixture_key=WRONG_KEY)
    accept("key-absent", "key-absent", edit(raw, key_text + b",", b""), fixture_key=None)
    refuse("wrong-key-checked", "wrong-key", wrong, 89, "mixed key", mixed=True)
    refuse("reserved-format", "reserved-format", field(b'"format":"M2-offer-1"'),
           84, "reserved")
    refuse("reserved-subject", "reserved-subject",
           field(b'"subject":"' + b'0' * 64 + b'"'), 84, "reserved")
    refuse("reserved-observer", "reserved-observer", field(b'"observer":"ordinary"'),
           84, "reserved")
    refuse("nested-duplicate", "nested-duplicate",
           edit(raw, pool, b'"pool":{"v0":2,"v1":3,"v1":3}'), 67, "duplicate key")
    refuse("equal-pool", "equal-pool", edit(raw, pool, b'"pool":{"v0":2,"v1":2}'),
           82, "two pool references hold one natural")
    refuse("bad-observer", "base", raw, 83, "observer", observer="trial-exact")
    refuse("nonempty-declarations", "nonempty-declarations", edit(raw, decl, nonempty),
           90, "declarations", mixed=True)
    refuse("mixed-and-declarations", "mixed-and-declarations", edit(wrong, decl, nonempty),
           89, "mixed key", mixed=True)
    refuse("named-mixed", "named-mixed", edit(raw, b'"start":"AG01"', b'"start":"MIX3"'),
           89, "mixed key")

    pairs = [
        ("base", "whitespace", ["source"], ["source"]),
        ("base", "top-order", ["source"], ["source"]),
        ("base", "nested-order", ["source"], ["source"]),
        ("base", "empty-list", ["source"], ["source"]),
        ("base", "linked", ["offer"], ["offer", "observer"]),
        ("base", "swap", ["source", "subject", "offer"], ["source", "subject", "offer"]),
        ("base", "grant", ["source", "offer"], ["source", "offer"]),
        ("base", "reading-value", ["source", "offer"], ["source", "offer", "key"]),
        ("base", "reading-absent", ["source", "offer"], ["source", "offer", "key"]),
        ("base", "unicode-literal", ["source", "offer"], ["source", "offer"]),
        ("unicode-literal", "unicode-escaped", ["source"], ["source"]),
        ("base", "mixed-good", [], []),
        ("base", "wrong-key-unchecked", ["source", "offer"], ["source", "offer", "key"]),
        ("base", "key-absent", ["source", "offer"], ["source", "offer", "key"]),
    ]
    packed = {
        "schema": "dot-0108-prepare-oracle-v1",
        "public_commit": COMMIT,
        "edition_pin": PIN,
        "fixture_byte_cap": MAX_FIXTURE,
        "cases": cases,
        "pairs": [{"left": left, "right": right, "changed_bytes": byte_changes,
                   "changed_metadata_fields": meta_changes}
                  for left, right, byte_changes, meta_changes in pairs],
    }
    manifest = (json.dumps(packed, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    out = write_new("BINDINGS.json", manifest, MAX_MANIFEST)
    print(f"sealed {len(cases)} cases and {len(pairs)} predicted pairs; "
          f"manifest {out['bytes']} bytes {out['sha256']}; RLIMIT_AS={cap}")


if __name__ == "__main__":
    main()
