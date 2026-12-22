"""Controlled adapter fixtures created for the card; no installed image."""
import json
import os
from pathlib import Path
import sys
from time import sleep

# Direct execution is intentional. No original repository modules are imported.
sys.path.insert(0, str(Path(__file__).absolute().parent.parent))
from model import evaluate
from runner import logical_view


def reply(o):
    print(json.dumps(o, ensure_ascii=False, separators=(",",":")), flush=True)


def main():
    target = sys.argv[1]
    request = json.loads(sys.stdin.buffer.readline())
    observer, doc = request["observer"], request["document"]
    if target == "hand":
        expected = {"status":"classified", "projection":{
            "public_actions":[], "later_readable_state":{}, "result":9}}
        if observer == "linked-exact":
            expected["projection"].update(selected_debit=[1,0], available=[0,0])
        reply(expected)
    elif target == "crash":
        return 7
    elif target == "hang":
        sleep(10)
    elif target in {"stdout-cap", "stderr-cap"}:
        fd = 1 if target == "stdout-cap" else 2
        os.write(fd, b"x" * 1024)
    elif target == "malformed":
        print("not-an-answer", flush=True)
    elif target == "duplicate":
        sys.stdout.write('{"status":"classified","status":"classified","projection":{}}\n')
    elif target == "trailer":
        reply({"status":"classified","projection":{}})
        print("")
    else:
        answer = logical_view(evaluate(doc, observer, evidence=False))
        if target == "wrong":
            if answer["status"] == "classified":
                answer["projection"]["public_actions"] = ["synthetic extra action"]
            else:
                answer = {"status":"classified","projection":{}}
        elif target == "wrong-type":
            assert answer["projection"]["result"] == 1
            answer["projection"]["result"] = True  # Python equality is not a wire comparison.
        elif target == "conditional":
            if observer == "ordinary":
                sleep(10)
        elif target != "right":
            raise ValueError("test stand-in")
        reply(answer)
    return 0


if __name__ == "__main__":
    sys.exit(main())
