"""Owned finite CLI fixtures for the 0193 logical runner, not a Loom adapter."""
import json
import sys
from time import sleep


def reply(body):
    sys.stdout.write(json.dumps(body,separators=(",",":"))+"\n")


def main(mode):
    raw=sys.stdin.buffer.readline(270_337)
    x=json.loads(raw)
    d=x["document"]
    observer=x["observer"]
    if mode == "mixed":
        mode = {"doc-001":"hang","doc-002":"crash","doc-003":"stdout-long","doc-004":"wrong-any"}[d["start"]]
    if mode == "hang":
        sleep(2)
        return
    if mode == "crash":
        sys.stderr.write("stand-in nonzero exit\n")
        raise SystemExit(7)
    if mode == "stdout-long":
        sys.stdout.write("s"*225)
        return
    if mode == "stderr-long":
        sys.stderr.write("e"*225)
        return
    if mode == "malformed":
        sys.stdout.write("{}\n{}\n")
        return
    if mode == "wrong-any":
        reply({"status":"classified","projection":{}})
        return
    assert d["start"]=="runner-leaf" and mode in ("right-leaf","wrong-type"),(mode,d["start"])
    # This one fixture is known: entry and one literal with W=2,C=0.
    # Returning false instead of zero should be a wrong result, not a parser
    # crash or an unnoticed host-language equality.
    p={"result":0 if mode=="right-leaf" else False,"public_actions":[],"later_readable_state":{}}
    if observer=="linked-exact":
        p.update(selected_debit=[1,0],available=[0,0])
    reply({"status":"classified","projection":p})


if __name__=="__main__":
    main(sys.argv[1])
