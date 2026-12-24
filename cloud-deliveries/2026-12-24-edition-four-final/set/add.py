"""Puts the documents of docs/ into edition 4's set in TREE.   python3 add.py TREE EVALUATOR
It can be run again on a tree that has them already: rows whose key begins with `M.` are taken out first. All other rows stay byte for byte, and so do the runner and its tests.
The records are those of the programs in second/, written from the page alone. Nothing is written if the reference evaluator, or the second of the two where it isn't silent, says another byte.
SET.tsv, KEYS.tsv, expected.tsv, starts.jsonl, records.jsonl.xz get new lines at their ends; README.md its numbers and two rows; SHA256SUMS is made anew; the number in a4_set.py and in the
two pages of reference/lean/E4. What compiled programs say of the documents comes later, with compiled.py."""
import hashlib, json, lzma, os, re, sys
from pathlib import Path
import build, second
from least import least
import facts, show, writer                      # of second/writer, on the path since `import second`
HERE = Path(__file__).resolve().parent; tree, evaluator = Path(sys.argv[1]), sys.argv[2]; T = tree / "compiler/m2/editions/E4/tests"; sha = lambda b: hashlib.sha256(b).hexdigest()
SENTENCES = dict(l.split("\t")[:2] for l in (HERE / "sentences.tsv").read_text(encoding="utf-8").splitlines()[1:])
TITLES = {"E4-a": "E4-a, What the reader takes", "E4-b": "E4-b, Table E4-b, prices", "E4-c": "E4-c, Names", "E4-d": "E4-d, Pre-entry decision", "E4-e": "E4-e, Interruptions", "E3-b": "E3-b, Charges and timing", "E3-c": "E3-c, Identity, continuations and calls", "E3-d": "E3-d, Pre-entry decision", "E3-e": "E3-e, Observation and interruption", "E3-g": "E3-g, frames"}
PAGE = (tree / "compiler/m2/editions/E4/EDITION.md").read_text(encoding="utf-8"); HEADINGS = []; part = ""
for l in PAGE.split("\n"):      # the letter and the bold words at the head of a paragraph: "E4-e, Limits of a build"
    if l.startswith("## E4-"): part = l[3:7]
    elif part and re.match(r"\*\*[^*]+\*\*", l): HEADINGS.append(part + ", " + l[2:].split("**")[0].rstrip("."))
TITLES["E4-i"] = "E4-i, Example"
SOURCE = {"v_later": "dot/0556, places without a document"}; EARLIER = "claude/cloud-2026-12-23-what-tests-miss"


def section(why, seen):
    """where the page gives the rule: the sentence for which the document was written, or the name at the end of its reason"""
    m = re.search(r"\(((?:(E[34]-[a-i])|MEMBERS)[^()]*)\)$", why)
    if seen: letter, _, words = SENTENCES[str(seen[0])].partition(" "); at = next((h for h in HEADINGS if words and h.startswith(letter) and words.lower() in h.lower()), TITLES.get(letter))
    elif m: at = m.group(1) if m.group(1) in HEADINGS or not m.group(2) else TITLES.get(m.group(2))
    else: at = None
    if words_of(at): return at
    raise SystemExit(f"no section of the page for: {why}")


def words_of(at): return at in HEADINGS or at in TITLES.values() or (at or "").startswith("MEMBERS, `") and "### " + at[9:] in (tree / "compiler/m2/editions/E4/MEMBERS.md").read_text(encoding="utf-8")


def swap(text, pattern, new, many=1):
    text, n = re.subn(pattern, lambda m: new, text)
    if n != many: raise SystemExit(f"{n} times and not {many}: {pattern}")
    return text


docs = build.load(); where = build.WHERE; rows = build.make(evaluator)
got = second.compare([(n, line.decode(), o, *rec[o]) for n, _, _, line, rec, _ in rows for o in build.OBS])
if second.bad(got): raise SystemExit("the programs written from the page say something else: " + str({n: got[n] for n in second.bad(got)}))
read = lambda n: (T / n).read_bytes().decode()
kept = {r[0] for r in (l.split("\t") for l in read("SET.tsv").splitlines()[1:]) if not r[3].startswith("M.")}
stays = lambda text, name: "".join(l + "\n" for i, l in enumerate(text.split("\n")[:-1]) if name(l) in kept or i == 0 and name(l) == "name")
first = lambda l: l.split("\t")[0]
table, keys, exp = (stays(read(n), first) for n in ("SET.tsv", "KEYS.tsv", "expected.tsv")); starts = stays(read("starts.jsonl"), lambda l: json.loads(l.encode())["start"])
recs = stays(lzma.decompress((T / "records.jsonl.xz").read_bytes()).decode(), lambda l: json.loads(l)[0])
for n, why, want, line, rec, seen in rows:
    if n in kept: raise SystemExit(f"{n} is in the set already")
    text, key, shown = line.decode(), "M." + n, set(); page = {}
    for o in build.OBS:
        c, t = second.SOURCES["ev4"](text, o); page[o] = c, t if c == 0 else ""; assert page[o] == rec[o], (n, o)
    L = [json.loads(x) for x in page["ordinary"][1].splitlines()]
    if L and "projection" in L[-1]:
        try: shown = {k for k in show.show(text, second.CHOICES) if not k.startswith("!")}
        except writer.Silent: pass
    have = sorted(shown | {key}); fact = facts.fact("M", None, L, page["ordinary"][0]) + ("; linked-exact: " + facts.fact("M", None, [], 2) if page["linked-exact"][0] != page["ordinary"][0] else "")
    table += "\t".join((n, "small", SOURCE.get(where[n], EARLIER), key, section(why, seen), re.sub(r"[\t\n\r]", " ", f"{why}. {fact}"), str(len(have)), sha(line))) + "\n"
    keys += n + "\t" + " ".join(have) + "\n"; starts += text
    for o in build.OBS: c, t = page[o]; exp += "%s\t%s\t%d\t%d\t%s\n" % (n, o, c, len(t.encode()), sha(t.encode())); recs += json.dumps([n, o, t], ensure_ascii=False) + "\n"
K = {first(l): l.split("\t")[1].split(" ") for l in keys.splitlines()[1:]}; small = [first(l) for l in table.splitlines()[1:] if l.split("\t")[1] == "small"]; every = {k for v in K.values() for k in v}
miss = every - {k for n in small for k in K[n]}
if miss: raise SystemExit(f"the small set misses {sorted(miss)}")
enough = len(least(K)); w = lambda n, t: (T / n).write_bytes(t.encode())
w("SET.tsv", table); w("KEYS.tsv", keys); w("expected.tsv", exp); w("starts.jsonl", starts); (T / "records.jsonl.xz").write_bytes(lzma.compress(recs.encode(), preset=9 | lzma.PRESET_EXTREME))
r = read("README.md"); r = swap(r, r"# the small set, \d+ documents", f"# the small set, {len(small)} documents"); r = swap(r, r"# all \d+", f"# all {len(K)}")
r = swap(r, r"The small set shows all \d+ keys(, and no smaller choice of these documents does\.|\. \d+ documents would be enough[^.\n]*\.)",
    f"The small set shows all {len(every)} keys" + (", and no smaller choice of these documents does." if enough == len(small) else f". {enough} documents would be enough: some of the older ones stay although a newer one shows their keys too."))
r = swap(r, r"\| F \| two faults that no other key found \|[^\n]*\|", "| F | two faults that no other key found | M | what the older documents don't see: one key for each of the newer ones, with its reason in its fact |")
r = swap(r, r"- It holds few starts for the operations of edition 3\.[^\n]*|- It has each priced row of edition 3[^\n]*", "- It has each priced row of edition 3 with each ending that the row can have, but few numbers for them. Run the set in `compiler/m2/editions/E3/tests` too.")
r = swap(r, r"- A document whose text isn't JSON(?:, such as one with the number 05,)? can't stand in `starts\.jsonl`\.[^\n]*", "- A document whose text isn't JSON, such as one with the number 05, can't stand in `starts.jsonl`. `compiler/m2/development/a4_texts.py` makes such texts and holds your program against them, with the same `--cmd`.")
w("README.md", r); w("SHA256SUMS", "".join(sha((T / f).read_bytes()) + "  " + f + "\n" for f in sorted(["KEYS.tsv", "README.md", "SET.tsv", "expected.tsv", "records.jsonl.xz", "run.py", "run_test.py", "starts.jsonl"])))
for f, pairs in {"compiler/m2/development/a4_set.py": ((r"The \d+ documents of a4-pair", f"The {len(K)} documents of a4-pair"), (r"[\d,]+ runs\. A run is one of", f"{4 * len(K):,} runs. A run is one of")),
        "reference/lean/E4/OPERATIONS.md": ((r"the \d+ documents of edition 4", f"the {len(K)} documents of edition 4"),), "reference/lean/E4/README.md": ((r"the \d+ documents of edition 4", f"the {len(K)} documents of edition 4"),)}.items():
    t = (tree / f).read_bytes().decode()
    for a, b in pairs: t = swap(t, a, b)
    (tree / f).write_bytes(t.encode())
alone = [n for n, g in got.items() if g["writer"] != "same"]
print(len(rows), "documents added,", len(K), "now,", len(small), "in the small set, least", enough, ",", len(every), "keys. Beside the reference evaluator only ev4 speaks of", len(alone), ":", *alone)
