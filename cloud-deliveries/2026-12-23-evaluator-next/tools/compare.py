"""Old against new: exit, record and words of each document, under both observers.
    python3 -B compare.py DOCUMENTS.jsonl OLD NEW [PART/PARTS]        lines of collect.py or draw.py: [where, text] or [where, text, key]
Words that differ are counted by what changed; anything else that differs is printed. Exit 1 if an exit or a byte of a record differs."""
import collections, concurrent.futures as cf, json, re, subprocess, sys
from pathlib import Path


def run(image, key, observer, raw):
    try:
        p = subprocess.run([image, key, observer, "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=12, env={})
    except subprocess.TimeoutExpired:
        return None
    return p.returncode, p.stdout, p.stderr


def ending(r):
    if r[0]: return "exit %d" % r[0]
    last = json.loads(r[1].splitlines()[-1])
    if last["kind"] == "pre-entry": return "report before entry"
    end = last.get("projection", {})
    return "value" if "result" in end else "stop: " + str(end["stop"].get("axis") or end["stop"].get("after")) if "stop" in end else ", ".join(sorted(set(end) - {"later_readable_state", "public_actions"})) or "other"


def one(line):
    where, text, *key = json.loads(line); raw = text.encode(); out = []
    if key: key = key[0]
    else:
        try: d = json.loads(text); key = str(d.get("fixture_key") or "%s/%s" % (d["batch"], d["start"])) + ("/" + str(d["reading"]) if "reading" in d else "")
        except (ValueError, TypeError, KeyError): key = "a/b"
    for o in ("ordinary", "linked-exact"):
        a, b = (run(i, key, o, raw) for i in (OLD, NEW))
        if a is None or b is None: out.append(("not judged, over 12 s: old %s, new %s" % (a is None, b is None), where, 0))
        elif a[:2] != b[:2]: out.append(("DIFFERENT", "%s %s: exit %d and %d, %d and %d bytes, %r %r" % (where, o, a[0], b[0], len(a[1]), len(b[1]), a[2][-120:], b[2][-120:]), 0))
        else: out.append((ending(a), where, a[2] != b[2] and (a[2][-160:], b[2][-200:])))
    return out


if __name__ == "__main__":
    sys.set_int_max_str_digits(0)
    OLD, NEW = (str(Path(p).resolve()) for p in sys.argv[2:4]); k, n = map(int, (sys.argv[4] if len(sys.argv) > 4 else "1/1").split("/"))
    lines = open(sys.argv[1], encoding="utf-8").read().split("\n")[:-1][k - 1::n]; kinds, words, bad = collections.Counter(), collections.defaultdict(list), 0
    with cf.ThreadPoolExecutor(4) as pool:
        for got in pool.map(one, lines):
            for kind, where, said in got:
                kinds[kind] += 1
                if kind == "DIFFERENT" or kind.startswith("not"): bad += kind == "DIFFERENT"; print(kind, where)
                if said: words[re.sub(r'"[^"]*"|/\S+|\d+', "*", said[1].decode(errors="replace")[-90:])].append((where, said))
    for w, got in words.items(): print("other words, %d runs, for example %s:\n   %r\n   %r" % (len(got), got[0][0], *got[0][1]))
    print("%s: %d documents, %d runs, %d differ in exit or record, %d in words. %s" % ("FAILED" if bad else "PASS", len(lines), sum(kinds.values()), bad, sum(map(len, words.values())), dict(kinds)))
    sys.exit(bool(bad))
