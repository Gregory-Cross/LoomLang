"""python3 stations.py RESULT.jsonl     for each rule and edition: how many documents each station refuses by itself, of those that the evaluator refuses for both observers

writer, emitter: a1_emit.prepare, a1_bundle.bundle. image: an offer written by hand, sent to the image of the right start; its two parts are the envelope
(child.c) and the first checks (a1_runtime.c). gate: the reader and the resolver of integration/, editions 2 and 3. `-`: no offer can show the fault."""
import json, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "standing"))
import wrong_documents as docs  # noqa: E402
rows = [json.loads(l) for l in open(sys.argv[1])]
table = defaultdict(list)
for r in rows:
    if all(x[0] == 2 for x in r["ref"].values()):
        table[r["rule"], docs.edition(r["start"])].append(r)
print("rule ed  docs writer emitter | shown envelope checks TAKEN | gate")
for (rule, ed), g in sorted(table.items()):
    shown = [r for r in g if r["hand"]]
    first = [r["hand"]["ordinary"] for r in shown]
    env = sum(h[3].endswith("envelope") or "frame" in h[3] for h in first)
    taken = [r for r in shown if any(h[1] != "refuses" for h in r["hand"].values())]
    print(f"{rule} E{ed} {len(g):5} {sum(bool(r['write']) for r in g):6} {sum(bool(r['emit']) for r in g):7} | {len(shown):5} {env:8} {len(shown)-env-len(taken):6} {len(taken):5} | {'-' if ed==1 else sum(bool(r['gate']) for r in g)}",
          "" if not taken else "  TAKEN: " + "; ".join(list(dict.fromkeys(r["what"] for r in taken))[:3]))
