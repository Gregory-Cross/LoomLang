"""Starts the two evaluators and brings their answers into one form. Written for this review; nothing is taken from the pull request.

LOOM_RUST and LOOM_REFERENCE name the two programs. An answer is a tuple:
  ("run", end, W paid, C paid, body, sample)   end: result, failure, work, construction, interrupted
  ("report", report)
  ("refused", kind, detail)                    kind: reader (byte, place), document, walk, grounds (number), operand
  ("none", why)                                a limit, a crash, a time-out
"""
import json, os, re, subprocess, sys

sys.set_int_max_str_digits(0)
RUST = os.environ.get("LOOM_RUST", "")
REF = os.environ.get("LOOM_REFERENCE", "")
SECONDS = 20


def pack(d):
    return json.dumps(d, separators=(",", ":"), ensure_ascii=False).encode()


def canon(d):
    return json.dumps(d, separators=(",", ":"), ensure_ascii=False, sort_keys=True).encode()


def call(command, text):
    try:
        p = subprocess.run(command, input=text, capture_output=True, timeout=SECONDS)
    except subprocess.TimeoutExpired:
        return None, b"", b"time"
    return p.returncode, p.stdout, p.stderr


def end_of(x):
    """The end and its body, from the members result, failure and stop."""
    here = [k for k in ("result", "failure", "stop") if k in x]
    if len(here) != 1:
        return "malformed", here
    if here[0] != "stop":
        return here[0], x[here[0]]
    stop = x["stop"]
    if set(stop) == {"axis"} and stop["axis"] in ("work", "construction"):
        return stop["axis"], None
    if set(stop) == {"cause"}:
        return "interrupted", stop["cause"]
    return "malformed", stop


SAYS = {"result": "returned", "failure": "failed", "work": "cut", "construction": "cut", "interrupted": "interrupted"}


def read_rust(code, out, err):
    if code == 2:
        if out:
            return "none", "a refusal with output"
        kind, _, words = err.decode().partition(": ")
        if kind == "reader":
            m = re.search(r' at byte (\d+), pointer "(.*)"\n\Z', words, re.S)
            return "refused", kind, (int(m[1]), m[2])
        if kind == "grounds":
            return "refused", kind, int(words.split()[0])
        return ("refused", kind, None) if kind in ("document", "walk", "operand") else ("none", "odd words: " + kind)
    if code != 0 or err:
        return "none", "exit %s %s %s" % (code, out[:150], err[:200])
    x = json.loads(out)
    if canon(x) + b"\n" != out:
        return "none", "not one canonical line"
    if x["end"] == "pre-entry":
        return ("report", x["report"]) if set(x) == {"end", "report"} else ("none", "members")
    end, body = end_of(x)
    if SAYS.get(end) != x["end"]:
        return "none", "end and body differ"
    sample = (x["selected_debit"], x["available"]) if "available" in x else None
    extra = set(x) - {"end", "paid", "result", "failure", "stop", "selected_debit", "available"}
    return ("none", "extra members") if extra else ("run", end, x["paid"]["work"], x["paid"]["construction"], body, sample)


def rust(text, observer="ordinary", program=None):
    return read_rust(*call([program or RUST, *(["--linked-exact"] if observer == "linked-exact" else [])], text))


def lines(record):
    """Only LF ends a line: a name in a record may hold a character that splitlines would cut at."""
    return [json.loads(x) for x in record.split("\n")[:-1]]


def read_ending(record):
    """The same from the last event and the last line only, for the many runs whose first run was read whole."""
    end = record.rfind("\n", 0, -1) + 1
    p = json.loads(record[end:])
    if p["kind"] == "pre-entry":
        return read_record(record)
    at = record.rfind('"kind":"private-event"')
    event = json.loads(record[record.rfind("\n", 0, at) + 1 : record.index("\n", at)])
    p = p["projection"]
    return "run", end_of(p)[0], *event["committed_pair"], end_of(p)[1], (p["selected_debit"], p["available"]) if "available" in p else None


def read_record(record):
    """What a record of the reference says about the end, the result and the amounts. The amounts are added up here from the single
    events and compared with the sum that the record itself gives."""
    rows = lines(record)
    last = rows[-1]
    if last["kind"] == "pre-entry":
        return ("report", last["report"]) if len(rows) == 1 else ("none", "lines beside a report")
    events = [r for r in rows if r["kind"] == "private-event"]
    paid = [sum(r["event_debit"][i] for r in events) for i in (0, 1)]
    if paid != events[-1]["committed_pair"]:
        return "none", "the record's own sum is wrong"
    p = last["projection"]
    end, body = end_of(p)
    sample = (p["selected_debit"], p["available"]) if "available" in p else None
    return "run", end, *paid, body, sample


def read_words(words):
    m = re.search(r"start has (\d+) pre-entry faults", words)
    if m:
        return "refused", "grounds", int(m[1])
    if "analysis as a live primitive operand" in words:
        return "refused", "operand", None
    m = re.search(r"at byte (\d+) \((.*)\)\n?\Z", words, re.S)
    if m:
        return "refused", "reader", (int(m[1]), "" if m[2] == "<document>" else m[2])
    return "refused", "walk" if "walk" in words else "document", None


def reference(text, observer="ordinary", records=False, read=read_record):
    try:
        d = json.loads(text)
        key = d["batch"] + "/" + d["start"]
        key.encode()
        assert "\0" not in key
    except Exception:
        key = "x/x"
    code, out, err = call([REF, key, observer, "program-stdin", str(len(text))], text)
    if code == 0 and not err:
        a = read(out.decode())
    elif code == 2 and not out:
        a = read_words(err.decode("utf-8", "backslashreplace"))
    else:
        a = "none", "exit %s %s" % (code, err[-200:])
    return (a, out.decode()) if records else a
