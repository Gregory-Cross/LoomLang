"""Run a start in the OCaml evaluator with L, and read the count out of its record."""
import json, subprocess, os
EXE = os.environ["LIVE_EXE"]
def raw(doc, observer="ordinary"):
    b = json.dumps(doc, separators=(",", ":")).encode()
    p = subprocess.run([EXE, doc["batch"] + "/" + doc["start"], observer, "program-stdin", str(len(b))], input=b, capture_output=True, timeout=60)
    return p.returncode, [json.loads(l) for l in p.stdout.decode().splitlines()], p.stderr.decode()
def run(doc):
    code, rows, err = raw(doc)
    if code or not rows or rows[-1]["kind"] != "public-projection": raise RuntimeError("exit %d %s" % (code, err[-200:]))
    ev, ch, paid, wrong = [], [], [0, 0], []
    for l in rows:
        if l["kind"] != "private-event": continue
        done = "commit" in l["terminal"]; ev.append([l["definition"] + "." + l["occurrence"], l["visit"], done]); paid = l["committed_pair"]
        for f in l["fragments"]:
            if f["phase"] == "LiveCheck":
                ch.append([f["values"], f["calls"], f["growth"], f["affordable"]])
                if f["limit"] != doc["grant"]["L"] or f["deficit"] != max(0, f["values"] + f["calls"] + f["growth"] - f["limit"]): wrong.append(l["site"])
    p = rows[-1]["projection"]; end = {k: p[k] for k in ("blocks", "result", "stop", "failure") if k in p}
    if "failure" in end: b = end["failure"]; b = b.get("payload", b); end["failure"] = {"definition": b["definition"], "arguments": b["arguments"]}
    return dict(checks=ch, events=ev, paid=paid, largest_alive=rows[-1]["largest_alive"], end=end, wrong=wrong, rows=rows)
