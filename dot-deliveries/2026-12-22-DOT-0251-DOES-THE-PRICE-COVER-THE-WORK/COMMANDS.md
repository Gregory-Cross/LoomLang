# Source-only verification

At 2026-12-22T23:51:14.108671903Z the cloud command clock was queried, then a serial Python 3.12.16 scan was performed under a 1 GiB virtual-memory cap. It read only the 21 staged public blobs in public-inputs.json. Each digest matched. The scan did not import or execute any repository code; its candidate-definition regex was supplemented by reading the ordinary call sites and the named headers. Candidate-definition absence alone is not a general C parser or link check.

Command, from this card's cloud scratch:

    flock <shared-check-lock> bash -c 'ulimit -v 1048576; python -B - <<"PY"
    from pathlib import Path
    import hashlib,json,re
    data=json.loads(Path("public-inputs.json").read_text())
    files=[]
    for f in data["files"]:
        q=Path("inputs")/f["path"]
        got=hashlib.sha256(q.read_bytes()).hexdigest()
        assert got==f["sha256"],f["path"]
        files.append((f["path"],q.read_text()))
    print("input hashes",len(files),"of",len(files),"match")
    for symbol in ("m1_nat_width","m1_nat_copy","m1_nat_clear","m1_nat_decimal","m1_nat_parse","live_acquire","live_allocated","live_release","live_freed"):
        hits=[]; definitions=[]
        for path,source in files:
            for m in re.finditer(r"\b"+symbol+r"\s*\(",source):
                hits.append((path,source[:m.start()].count("\n")+1))
            for m in re.finditer(r"(?m)^\s*(?:static\s+|inline\s+)*(?:[a-zA-Z_][\w]*\s+|[a-zA-Z_][\w]*\s*\*\s*)+"+symbol+r"\s*\([^;{}]*\)\s*\{",source):
                definitions.append((path,source[:m.start()].count("\n")+1))
        print(symbol,"call/name sites",len(hits),"candidate definition headers",definitions)
    print("python only; no source executed")
    PY
    python -B --version'

Observed:

    input hashes 21 of 21 match
    m1_nat_width call/name sites 4 candidate definition headers []
    m1_nat_copy call/name sites 2 candidate definition headers []
    m1_nat_clear call/name sites 8 candidate definition headers []
    m1_nat_decimal call/name sites 2 candidate definition headers []
    m1_nat_parse call/name sites 4 candidate definition headers []
    live_acquire call/name sites 3 candidate definition headers []
    live_allocated call/name sites 1 candidate definition headers []
    live_release call/name sites 2 candidate definition headers []
    live_freed call/name sites 1 candidate definition headers []
    python only; no source executed
    Python 3.12.16

Other commands: `nl -ba` and `sed -n` over the named public source files and `grep -nE` for specific symbol names, source includes and call sites. No source compilation or runtime replay. NOT RUN: pricing ratio experiment, build, proof of actual physical allocation/lifetimes, installed machine work.
