"""sentence(key) -> (place, the page's own words). python3 sentences.py PAGE-FOLDER checks that each quote stands on the page."""
import os, sys, fnmatch
T = [l.rstrip("\n").split("\t") for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sentences.tsv"), encoding="utf-8")]
def sentence(key):
    best = None
    for k, place, text in T:
        if (key.startswith(k) or "*" in k and fnmatch.fnmatch(key, k + "*")) and (best is None or len(k) > len(best[0])): best = (k, place, text)
    if best is None: raise KeyError(key)
    return best[1:]
if __name__ == "__main__":
    text = "".join(open(os.path.join(sys.argv[1], n), encoding="utf-8").read() for n in ("EDITION.md", "MEMBERS.md", "DIVISION-PRICE.md"))
    bad = [k for k, _, q in T if q not in text]; print(len(T), "quotes,", len(bad), "not on the page", bad); sys.exit(bool(bad))
