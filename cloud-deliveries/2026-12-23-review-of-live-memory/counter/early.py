"""A build that lets a tuple go right after its last read: what the count must still know. Author: the reviewer."""
from examples import start, defs, B
from run_replay import run, IMG
from replay import replay
d = start(defs(("main", ["x"], ("let", "a", ("tuple", ("tuple", "x")), ("add", ("length", ("let", "b", ("get", "a", "zero"), "b")), "x")))))
code, lines, err = run(IMG, d); print(replay(d, lines), lines[-1]["projection"]["result"])
print([ (l["site"], l["event"]) for l in lines if any(f["phase"] == "LiveCheck" for f in l.get("fragments", []))])
