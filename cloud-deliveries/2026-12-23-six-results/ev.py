"""ev.py: run one start (a dict) on an evaluator image. run(image, doc, observer) -> (exit, stdout bytes, stderr, seconds).
The document goes in on standard input ('program-stdin'), so nothing is written to disk."""
import json, subprocess, time, hashlib, sys
def enc(d): return json.dumps(d, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()
def run(image, doc, observer='ordinary', limit=60, raw=None):
    b = raw if raw is not None else enc(doc); t = time.time()
    p = subprocess.run([image, doc['batch'] + '/' + doc['start'], observer, 'program-stdin', str(len(b))], input=b, capture_output=True, timeout=limit)
    return p.returncode, p.stdout, p.stderr.decode(errors='replace')[:400], time.time() - t
def last(out): return json.loads(out.splitlines()[-1])
if __name__ == '__main__':
    d = json.load(open(sys.argv[2])); c, o, e, s = run(sys.argv[1], d); print(c, len(o), hashlib.sha256(o).hexdigest(), round(s, 2), e); print(json.dumps(last(o).get('projection', last(o)), ensure_ascii=False) if o else '')
