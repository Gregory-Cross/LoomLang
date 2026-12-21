#!/usr/bin/env python3
"""Audit returned bytes, roster, form round-trips and projections; import neither model."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import resource


limits = resource.getrlimit(resource.RLIMIT_AS)
assert all(0 < v <= 1024**3 for v in limits), limits


def load(path, limit):
    with Path(path).open("rb") as file:
        raw = file.read(limit + 1)
    assert len(raw) <= limit
    assert not raw.startswith(b"\xef\xbb\xbf") and b"\r" not in raw and raw.endswith(b"\n")
    return raw


forecast = json.loads(load("EDITS.json", 2 * 1024 * 1024))
result = json.loads(load("RESULTS.json", 2 * 1024 * 1024))
fixtures = [json.loads(x) for x in load("SYNTHETIC.jsonl", 1024 * 1024).splitlines()]
index = {r["case"]: r["source"].encode("ascii") for r in fixtures}
assert len(index) == len(set(index.values())) == len(fixtures) <= 2400

# Reconstruct the supplied seeds directly from their compact spellings. Separate
# lexical segmentation and byte editing from the production of the fixture IDs.
lex = re.compile(rb"[A-Za-z_][A-Za-z0-9_]*|[0-9]+|[\[\],=]")
seed_bytes = (
    b"def f[]=a[]",
    b"def f[x,y]=a[x,b[],c[7,y]]",
    b"def f[x]=a[b[c[x]],d[0]] def g[z]=z",
)
alphabet = b"def x 7 [ ] , =".split()
label_expected = {}
for j, spelling in enumerate(seed_bytes, 1):
    atoms = lex.findall(spelling)
    assert b"".join(atoms) == spelling.replace(b" ", b"")
    s = f"S{j}"
    label_expected[(s, "seed", None, None, None)] = b" ".join(atoms)
    for k in range(len(atoms) + 1):
        if k < len(atoms):
            label_expected[(s, "prefix", k, None, None)] = b" ".join(atoms[:k])
            dropped = atoms.copy()
            removed = dropped.pop(k)
            label_expected[(s, "delete", k, removed, None)] = b" ".join(dropped)
            for tag in alphabet:
                if tag == removed:
                    continue
                replaced = atoms.copy()
                replaced[k] = tag
                label_expected[(s, "replace", k, removed, tag)] = b" ".join(replaced)
        for tag in alphabet:
            inserted = atoms.copy()
            inserted.insert(k, tag)
            label_expected[(s, "insert", k, None, tag)] = b" ".join(inserted)
assert len(label_expected) <= 2400

label_ids, seen, by_seed, by_source = set(), set(), defaultdict(set), defaultdict(list)
for label in forecast["labels"]:
    def opt(key):
        return label[key].encode("ascii") if key in label else None
    key = label["seed"], label["operation"], label.get("index"), opt("old"), opt("new")
    assert key not in seen
    assert label["label"] not in label_ids
    seen.add(key)
    label_ids.add(label["label"])
    found = index[label["case"]]
    assert found == label_expected[key]
    assert label["token_count"] == len(lex.findall(found))
    operation = label["operation"]
    if operation in {"delete", "replace", "insert"}:
        starts = [m.start() for m in lex.finditer(found)] + [len(found)]
        assert label["edit_byte_in_candidate"] == starts[label["index"]]
    by_seed[label["seed"]].add(found)
    by_source[label["case"]].append(label)
assert seen == set(label_expected)
assert set(index.values()) == set(label_expected.values())
assert forecast["counts"] == {"labels": len(seen), "unique": len(index)}
assert set(result["actual"]) == set(index) == set(forecast["unique_predictions"]) == set(by_source)

# Independent token-spans check. For admitted results, re-emit each grammar
# constructor, compare every lexeme in order, and verify every recorded span.
# For refusals, check the saved token start/EOF and the state's permitted class.
word = re.compile(rb"[A-Za-z_][A-Za-z0-9_]*")
natural = re.compile(rb"(?:0|[1-9][0-9]*)")
sites = {
    "top": ("def", lambda t: t is None or t == b"def"),
    "name": ("word", lambda t: t is not None and word.fullmatch(t)),
    "parameter_open": ("[", lambda t: t == b"["),
    "parameter_first": ("word or ]", lambda t: t is not None and (t == b"]" or word.fullmatch(t))),
    "parameter_after_comma": ("word", lambda t: t is not None and word.fullmatch(t)),
    "parameter_separator": (", or ]", lambda t: t in (b",", b"]")),
    "equals": ("=", lambda t: t == b"="),
    "body": ("expression", lambda t: t is not None and (word.fullmatch(t) or natural.fullmatch(t))),
    "argument_first": ("expression or ]", lambda t: t is not None and
                       (t == b"]" or word.fullmatch(t) or natural.fullmatch(t))),
    "argument_after_comma": ("expression", lambda t: t is not None and
                             (word.fullmatch(t) or natural.fullmatch(t))),
    "argument_separator": (", or ]", lambda t: t in (b",", b"]")),
}


def round_trip(projection, tokens, end):
    i = 0

    def take(raw):
        nonlocal i
        t = tokens[i]
        assert t.group() == raw
        i += 1
        return list(t.span())

    def written_name(w):
        b = w["spelling"].encode("ascii")
        assert word.fullmatch(b)
        assert take(b) == w["span"]

    def expression(node):
        start = i
        tag = node["form"]
        if tag == "Reference":
            written_name(node["word"])
        elif tag == "Literal":
            digits = node["digits"].encode("ascii")
            assert natural.fullmatch(digits)
            take(digits)
        else:
            assert tag == "Apply"
            written_name(node["head"])
            take(b"[")
            for n, arg in enumerate(node["arguments"]):
                if n:
                    take(b",")
                expression(arg)
            take(b"]")
        assert node["span"] == [tokens[start].start(), tokens[i - 1].end()]

    for decl in projection["definitions"]:
        start = take(b"def")[0]
        written_name(decl["name"])
        take(b"[")
        for n, p in enumerate(decl["parameters"]):
            if n:
                take(b",")
            written_name(p)
        take(b"]")
        take(b"=")
        expression(decl["body"])
        assert decl["span"] == [start, tokens[i - 1].end()]
    assert i == len(tokens) and projection["eof_byte"] == end


verdicts, refused_sites = Counter(), Counter()
for c in fixtures:
    cid = c["case"]
    text = index[cid]
    tokens = list(lex.finditer(text))
    assert b" ".join(m.group() for m in tokens) == text
    assert (len(tokens), len(text)) == (c["token_count"], c["byte_count"])
    assert len(tokens) <= 64 and len(text) <= 256
    a = result["actual"][cid]
    p = forecast["unique_predictions"][cid]
    assert 0 < a["transitions"] <= 256 and 0 < p["transitions"] <= 256
    assert {k: v for k, v in p.items() if k != "transitions"} == {
        k: v for k, v in a.items() if k != "transitions"
    }
    posmap = {m.start(): m.group() for m in tokens}
    for e in a["edges"]:
        accept = b"def" if e["edge"] == "declaration_boundary" else b"]"
        assert posmap[e["byte"]] == accept
    r = a["result"]
    verdicts[r["status"]] += 1
    if r["status"] == "READ":
        round_trip(r, tokens, len(text))
    else:
        assert r["status"] == "REFUSED" and r["code"] == "read.syntax"
        site = a["refusal_site"]
        refused_sites[site] += 1
        at = r["at"]["source_offset"]
        if r["actual"]["kind"] == "End_of_source":
            assert at == len(text)
            struck = None
        else:
            assert r["actual"]["kind"] == "Token"
            struck = posmap[at]
            assert struck == r["actual"]["spelling"].encode("ascii")
        expectation, allowed = sites[site]
        assert r["expected"] == expectation and not allowed(struck)
assert set(refused_sites) == set(sites)

counts = {r["case"]: r["token_count"] for r in fixtures}
byte_length_alternates = {}
for model, row in result["controls"].items():
    hits = row["different_case_ids"]
    assert len(hits) == len(set(hits)) == row["different_unique"] and hits
    assert row["compared_unique"] == len(index)
    assert 0 < row["max_transitions"] <= 256
    assert row["minimum_witness"]["case"] == min(hits, key=lambda c: (counts[c], index[c]))
    by_length = min(hits, key=lambda c: (counts[c], len(index[c]), index[c]))
    if by_length != row["minimum_witness"]["case"]:
        byte_length_alternates[model] = {"case": by_length, "source": index[by_length].decode("ascii"),
                                         "bytes": len(index[by_length])}
assert result["verdict"] == "AGREE" and result["capped"] == 0
print(json.dumps({"audit": "PASS", "rlimit_as_soft_hard_bytes": limits,
                  "label_to_bytes": len(seen), "unique": len(index),
                  "unique_by_seed": {k: len(v) for k, v in by_seed.items()},
                  "read_form_round_trips": verdicts["READ"],
                  "refusal_token_and_class_checks": verdicts["REFUSED"],
                  "refusal_sites": dict(refused_sites), "mutant_minima_verified": len(result["controls"]),
                  "if_token_count_then_byte_length_then_lexicographic": byte_length_alternates,
                  "peak_rss_kib_linux": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss},
                 sort_keys=True))
