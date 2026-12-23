"""One run of the reference evaluator. ref.run(REF, document, observer) -> (exit, stdout bytes, stderr text); document: dict or exact bytes.
Records are the lines of stdout. Observers: ordinary, linked-exact."""
import json, subprocess
def raw(d):
    return d if isinstance(d, bytes) else json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode()
def run(ref, d, observer="ordinary", timeout=300):
    b = raw(d)
    try: j = json.loads(b); name = j["fixture_key"] + "/" + j["reading"] if "fixture_key" in j else "%s/%s" % (j["batch"], j["start"])
    except Exception: name = "x/x"
    p = subprocess.run([ref, name, observer, "program-stdin", str(len(b))], input=b, capture_output=True, timeout=timeout)
    return p.returncode, p.stdout, p.stderr.decode("utf-8", "replace")
def records(out): return [json.loads(l) for l in out.splitlines()]
