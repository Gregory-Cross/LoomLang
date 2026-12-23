"""python3 -B older.py OLD NEW FILES... : the records of the older profiles, byte for byte, both observers.
FILES are start documents (.json) or lists of them (.jsonl). Exit code and words count too. OLD and NEW are evaluators."""
import collections, json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

old, new = sys.argv[1:3]
docs = []
for f in sys.argv[3:]:
    b = open(f, "rb").read()
    docs += b.splitlines() if f.endswith(".jsonl") else [b]


def one(job):
    b, observer = job
    try: key = "{batch}/{start}".format(**json.loads(b))
    except Exception: key = "start/unread"
    def run(e):
        try:
            p = subprocess.run([e, key, observer, "program-stdin", str(len(b))], input=b, capture_output=True, timeout=30)
            return p.returncode, p.stdout, p.stderr
        except subprocess.TimeoutExpired: return "no end within 30 s",
        except ValueError: return "a key that can't be an argument",
    a, c = run(old), run(new)
    return (a[0], a == c), key


with ThreadPoolExecutor(3) as pool: out = list(pool.map(one, [(b, o) for b in docs for o in ("ordinary", "linked-exact")]))
for (code, same), n in collections.Counter(k for k, _ in out).most_common(): print(f"{n:6} runs, exit {code}: {'equal bytes' if same else 'DIFFERENT'}")
for k, key in out:
    if not k[1]: print("DIFFERENT", key)
sys.exit(any(not k[1] for k, _ in out))
