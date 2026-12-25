import json,hashlib
def rows(tree):
    """the starts of edition 4's set in which a call may fit no rule"""
    E=tree/"compiler/m2/editions/E4/tests"; names={l.split("\t")[-1]:l.split("\t")[0] for l in (E/"SET.tsv").read_text(encoding="utf-8").strip("\n").split("\n")[1:]}
    for l in (E/"starts.jsonl").read_bytes().split(b"\n")[:-1]:
        n=names[hashlib.sha256(l+b"\n").hexdigest()]
        if n in ("unmatched-or-l","unmatched-mul-l","12-none-unmatched","meets-ruled-call-hold-no-rule"): yield n,l
