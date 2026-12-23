"""Which sentences of a page of edition 3 have no test.

  python3 -I -B sentences.py PAGE            what changed for the sentences of PAGE, and which of them have no test
  python3 -I -B sentences.py PAGE all        a line for every sentence

sentences.jsonl binds each sentence by its section and its words, so lines and order may change freely. White space and the targets of links don't
count. The head rows of the three tables are known by heart (HEADS): a changed one is a new sentence. A sentence that stands more than once in a section is one entry; the entry holds for each place.
A row has either `tests` (documents that notice a planted fault which breaks the sentence; in `written` those that were written for it, where no
fault could be planted) or `why` it can't be tested by a document (WHY below).
Exit 0: every sentence of PAGE is bound, and has a test or a reason, and no bound sentence is gone. Exit 1: some are new, changed, gone or moved to
another section: read them, write tests, bind them, take the rows of the gone ones out."""
import difflib, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WHY = {
    "WORD": "explains a word, a table head or how to read the page; it demands nothing of a run",
    "SOURCE": "names a source; what it demands is said by other sentences",
    "OTHER": "speaks of other editions or other pages, which this set doesn't run",
    "BOUND": "speaks of the descriptor file, which is bound outside the document",
    "FRAME": "speaks of the image's frame, its stack, its transport or of storage; no short document can cause such a fault",
    "INSIDE": "orders steps inside one event that no record shows; only a probe or the live record could",
    "GUARD": "asks a program to check itself; a sound one never fails it, so no document brings the case about",
    "JUDGE": "tells the reader of evidence what to bind or compare",
    "FILES": "speaks of named files of the edition",
    "PAST": "historical text that another sentence replaces",
}
HEADS = ("| Row | W / C or class | Condition and action |", "| Category | Cause | Locus | Extras |", "| transition | further members |")
STOP = re.compile(r"(?<=[.!?])\s+(?=[A-Z*“\[>])")


def plain(words):
    return " ".join(re.sub(r"\]\([^)]*\)", "]", words).split())


def sentences(page):
    """(section, words) in the order of the page. A table row is one sentence. Headings, rulers and head rows are left out."""
    section = "top"
    for line in page.split("\n"):
        line = line.strip()
        if line.startswith("#"):
            section = line.lstrip("# ").split(" · ")[0]
        elif line.startswith("|"):
            if not re.fullmatch(r"[|\-: ]+", line) and line not in HEADS:
                yield section, plain(line)
        elif line:
            for part in STOP.split(re.sub(r"^>\s*", "", line)):
                yield section, plain(part)


def report(page, rows):
    """(state, section, words, row, earlier words) for each different sentence of the page, and the rows whose sentence is gone."""
    bound, by_words, seen, used, out = {}, {}, set(), set(), []
    for r in rows:
        bound[r["section"], r["words"]] = r
        by_words.setdefault(r["words"], r)
    here = list(dict.fromkeys(sentences(page)))
    present = set(here)
    for key in here:
        section, words = key
        r, state, was = bound.get(key), "bound", None
        if not r and words in by_words:
            r, state = by_words[words], "moved"
        if not r:
            free = [w for s, w in bound if (s, w) not in present]
            near = difflib.get_close_matches(words, free, 1, 0.7)
            state = "changed" if near else "new"
            if near:
                was, r = near[0], by_words[near[0]]
        if r:
            used.add((r["section"], r["words"]))
        if state in ("bound", "moved") and not r.get("tests") and r.get("why") not in WHY:
            state = "no test"
        out.append((state, section, words, r, was))
    return out, [r for r in rows if (r["section"], r["words"]) not in used]


def main(argv):
    if len(argv) not in (1, 2) or argv[1:] not in ([], ["all"]):
        raise SystemExit(__doc__ or "wrong command; see README.md")
    rows = [json.loads(line) for line in open(HERE / "sentences.jsonl", encoding="utf-8")]
    for r in rows:                                             # a document that is gone tests nothing
        if "tests" in r:
            r["tests"] = [n for n in r["tests"] if (HERE / "documents" / (n + ".json")).exists()]
    out, gone = report(open(argv[0], encoding="utf-8").read(), rows)
    count = {}
    for state, section, words, r, was in out:
        tested = r and (r.get("tests") or [])
        kind = state if state not in ("bound", "moved") else "tested" if tested else "can't be tested"
        count[kind] = count.get(kind, 0) + 1
        if state == "bound" and len(argv) == 1:
            continue
        print("%-8s %s: %s" % (state.upper(), section, words))
        if was:
            print("         before: %s" % was)
        if r and state != "no test":
            print("         " + ("tests: " + " ".join(tested) if tested else "no test: " + str(r.get("why"))))
    for r in gone:
        print("GONE     %s: %s\n         tests: %s" % (r["section"], r["words"], " ".join(r.get("tests", [])) or r.get("why")))
    print("%d different sentences: %s; %d bound sentences are gone" % (len(out), ", ".join("%d %s" % (n, k) for k, n in sorted(count.items())), len(gone)))
    return int(not out or bool(gone) or any(state in ("new", "changed", "moved", "no test") for state, *_ in out))


if __name__ == "__main__":
    if sys.stdout:
        sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace", newline="\n")
    sys.exit(main(sys.argv[1:]))
