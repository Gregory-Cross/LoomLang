"""Every document of KEEP-ALL whose program the compiler takes, as a real compiled program: whole output against the evaluator, both observers.
python3 -B compiled_keep.py REPO REF NEW_FOLDER KEEP-ALL-*.jsonl"""
import collections, concurrent.futures as cf, json, sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "shared" / x) for x in ("compiled", ".")]
import linux_images, ref
A = linux_images.load(sys.argv[1]); REF, OUT = sys.argv[2], Path(sys.argv[3]); OUT.mkdir(); build = A.workshop(OUT)[0]
import a1_emit
def one(a):
    raw = a["document"].encode() if "document" in a else bytes.fromhex(a["document_hex"]); answer = []
    try: program = build(a["card"] + a["name"], json.loads(raw), "production", [])
    except (ValueError, KeyError, TypeError, AttributeError, IndexError) as e: program = e
    except SystemExit as e: return a, ["did not compile " + str(e)[:200]]
    for o in ("ordinary", "linked-exact"):
        code, out, err = ref.run(REF, raw, o)
        if isinstance(program, Exception): got = "rules not supported yet" if "rules not supported" in str(program) else "refused by the reader"
        else:
            try: c, text, _, live = linux_images.child(program, a1_emit.prepare(raw, o)[1]); got = "same bytes" if (c, text.encode()) == (0, out) and out else "refused by the program" if c == 2 and not text else "other"
            except ValueError: got = "refused by the reader"
            except (KeyError, TypeError, AttributeError, IndexError) as e: got = "refused by the reader with a Python " + type(e).__name__
        answer.append(("answered" if code == 0 else "refused") + " / " + got)
    return a, answer
rows = [json.loads(l) for f in sys.argv[4:] for l in open(f, encoding="utf-8")]
with cf.ThreadPoolExecutor(4) as pool: done = list(pool.map(one, rows))
for k, n in sorted(collections.Counter((a["card"], x) for a, r in done for x in r).items()): print("  %s evaluator %-45s %d" % (*k, n))
bad = [(a["card"], a["name"], x) for a, r in done for x in r if x.split(" / ")[-1] == "other" or x.startswith("answered / refused") or x == "refused / same bytes" or x.startswith("did not")]
print("different:", len(bad)); [print("   ", *b) for b in bad]
