"""python3 -B rows2.py E3-FOLDER   corrects sentences.jsonl for trial change 2. The tests are documents that failed on a planted fault (fault in brackets)."""
import json, re, subprocess, sys, pathlib
T = pathlib.Path(sys.argv[1])/"tests"; q = T/"sentences.jsonl"
rows = [json.loads(l) for l in open(q, encoding="utf-8")]
sys.path.insert(0, str(T.resolve())); import sentences as s
page = (T.parent/"EDITION.md").read_text(encoding="utf-8")
order = list(dict.fromkeys(s.sentences(page)))
new = {
 "The labels are K0 and H0 and no others.": ["canonical-is-K0", "hash-is-H0"],                                                      # f-labels
 "Every formation gets fresh backing, also when an equal value is there already.": "INSIDE",
 "SOURCE · A06–08, except for the names of formed values.": "SOURCE",
 "For the empty tuple and for none reuse an equal rooted entry first.": ["a-head-without-child-asks-for-the-empty-tuple", "another-choice-over-the-empty-tuple-is-not-none", "length-of-a-number-of-33-digits"],
 "SOURCE · Names of formed values, decided by the owner.": "SOURCE",
 'The k-th value formed in a run is written ["formed",k].': ["prices-of-compare", "wide-numbers", "rules-count-down-until-none-fits"],                    # f-compound, f-natural, f-counter
 "This holds also when it equals an earlier formed value, a value of the document, zero, none or the empty tuple.": ["names-of-a-length-the-document-has", "stop-commit-at-an-add-with-its-exact-price", "names-of-formed-values-in-analysis-and-rules", "a-formed-case-shares-no-name", "a-head-without-child-takes-a-formed-empty-tuple"],   # f-seeded, f-zero, f-compound, f-none, f-empty
 "One count from 1 covers tuples, cases and naturals together and advances only at a Commit.": ["six-fields-over-analyses-rules-and-compare", "a-loop-that-ends", "wrong-kinds-in-get"],   # f-counter
 "No event has the member `interned`.": ["prices-of-compare", "stop-commit-at-case", "a-case-over-the-empty-tuple-of-the-document"],                   # f-interned
 "What the contract says under 42, 44, 50 and 121 about hits, and about an equal value that keeps its name, doesn't hold for these two names.": ["names-of-a-length-the-document-has", "a-formed-case-shares-no-name"],
 "ZeroSeed and ZeroNew separate the name of a seeded zero from the name of a formed one.": "FILES"}
out, gone = s.report(page, rows)
old = {(r["section"], r["words"]): r for r in rows}; made = []
for state, section, words, r, was in out:
    if state == "bound": row = old[section, words]
    elif state == "changed": row = dict(r, words=words)
    elif words.startswith("PROPOSED · Use descriptor.json"): row = dict(section=section, words=words, why="BOUND")
    else:
        v = new[words]; row = dict(section=section, words=words, **(dict(why=v) if isinstance(v, str) else dict(tests=v)))
    made.append(row)
q.write_bytes("".join(json.dumps(r, ensure_ascii=False)+"\n" for r in made).encode())
