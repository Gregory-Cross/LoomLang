#!/usr/bin/env python3
"""A stand-in for a stranger's own evaluator, with its own command line and words:   mine.py eval FILE --observer NAME
Record on standard output and exit 0; a refusal is "NO: ..." on standard output and exit 7.
Inside it asks the evaluator named by LOOM_REF. LOOM_FAULT plants one fault in what it answers."""
import json, os, re, subprocess, sys


def own(words):
    """The reference's refusal, said another way."""
    words = re.sub(r"^program: (start document: )?", "", words)
    m = re.search(r"has (\d+) pre-entry faults", words)
    if m:
        return "%s separate defects in this start" % m[1]
    m = re.fullmatch(r"(.*) at byte (\d+) \((.*)\)", words)
    if m:
        return "byte %s, %s: cannot read on (%s)" % (m[2], m[3] or "top", m[1])
    what, _, where = words.partition(" at /")
    return "/%s is wrong: %s" % (where, "".join(reversed(what.split(" ", 1)[0:1])) + " ... " + what.split(" ", 1)[-1])


def main():
    _, verb, path, flag, observer = sys.argv
    assert verb == "eval" and flag == "--observer"
    raw, fault = open(path, "rb").read(), os.environ.get("LOOM_FAULT", "")
    try:
        d = json.loads(raw)
        key = "%s/%s" % (d["batch"], d["start"])
    except (ValueError, KeyError):
        key = "x/x"
    p = subprocess.run([os.environ["LOOM_REF"], key, observer, "program-stdin", str(len(raw))], input=raw, capture_output=True)
    if p.returncode == 0:
        out = p.stdout
        if fault == "price":                      # compare costs one unit of work more than it should
            dear = lambda l: b'"event":"compare"' in l and json.loads(l).get("event") == "compare"
            out = b"\n".join(re.sub(rb'"requested":\[(\d+),', lambda m: b'"requested":[%d,' % (int(m[1]) + 1), l) if dear(l) else l for l in out.split(b"\n"))
        if fault == "refuses" and b'"event":"length"' in out:
            print("NO: length is unknown")
            return 7
        sys.stdout.buffer.write(out)
        return 0
    words = own(p.stderr.decode().strip())
    if fault == "lazy":
        words = "unsupported"
    if fault == "silent":
        words = ""
    if fault == "count":
        words = re.sub(r"^(\d+) separate", lambda m: "%d separate" % (int(m[1]) + 1), words)
    if fault == "byte":
        words = re.sub(r"^byte (\d+)", lambda m: "byte %d" % (int(m[1]) + 1), words)
    if fault == "reason" and "/schedule/selection/1" in words:
        words = "/builtin_pool is wrong: something else"
    if fault == "accepts" and "unknown member" in words.replace(" ... ", " "):
        print("{}")
        return 0
    if fault == "leaks":
        sys.stderr.write("NO: " + words)
        print('{"kind":"private-event"}')
        return 7
    print("NO: " + words if words else "")
    return 7


sys.exit(main())
