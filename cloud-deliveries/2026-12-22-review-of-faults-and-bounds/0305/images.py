"""Compiled programs of edition 3 against the reference evaluator, whole output bytes. `Side` builds one program (one gcc link; common objects reused)
and runs it. TOOLS is the folder `shared` of cloud-deliveries/2026-12-22-review-of-stops-and-refusals (linux_images.py); REPO this repository."""
import collections, concurrent.futures as cf, hashlib, json, sys
from pathlib import Path
from documents import evaluate, wire
class Side:
    def __init__(self, repo, tools, ref, folder):
        sys.path[:0] = [tools + "/compiled"]
        import linux_images
        self.child, self.a, self.ref = linux_images.child, linux_images.load(repo), ref
        import a1_emit
        self.prepare = a1_emit.prepare; Path(folder).mkdir(); self.make = self.a.workshop(Path(folder))[0]
    def build(self, name, d, mode="production", edits=()):
        plain = json.loads(json.dumps(d)); plain["context"]["schedule"] = "no-external-interruption"
        return self.make(name, plain, mode, list(edits))
    def pair(self, image, d, observer):
        """(sort of the outcome, equal?, digest and length of the compiled output, the evaluator's output)"""
        text = wire(d); code, want, err = evaluate(self.ref, text, observer)
        try: offer = self.prepare(self.a.raw(d), observer)[1]
        except ValueError as e: got, state = b"", ("refused by the reader", str(e))
        else:
            c, out, e, live = self.child(image, offer); got = out.encode()
            whole = live.get("blocks_allocated") == live.get("blocks_freed") and live.get("owners_acquired") == live.get("owners_released") and live.get("evidence") == "ok"
            state = (c, e.strip() or ("" if whole else "live counts"))
        if code: return "both refuse" if got == b"" and state != (0, "") else "ONE REFUSES", got == b"" and state != (0, ""), (state, err.strip()), want
        last = json.loads(want.splitlines()[-1]); p = last.get("projection", {})
        sort = last["kind"] if last["kind"] == "pre-entry" else "return" if "result" in p else "failure" if "failure" in p else "cut " + p["stop"]["axis"] if "axis" in p["stop"] else "stop " + d["context"]["schedule"]["after"]
        return sort, state == (0, "") and got == want, (hashlib.sha256(got).hexdigest(), len(got), state), want
