#!/usr/bin/env python3
"""Build the reference evaluator on Linux and run start documents. NOT the pinned Windows build."""
import hashlib, json, os, pathlib, resource, runpy, shutil, subprocess, sys, tempfile, time
P = pathlib.Path
if hasattr(sys, "set_int_max_str_digits"): sys.set_int_max_str_digits(0)   # numbers of any size
def need(ok, msg):
    if not ok: raise SystemExit(msg)
USAGE = "usage: python3 linux-quickstart.py BUILD {build|run START.json [ordinary|linked-exact]|suites}"
need(len(sys.argv) >= 3, USAGE)
repo, out, mode = P(__file__).resolve().parents[2], P(sys.argv[1]).resolve(), sys.argv[2]
extra = sys.argv[3:]
need(mode in ("build", "suites") and not extra or mode == "run" and len(extra) in (1, 2), USAGE)
observer = extra[1] if len(extra) == 2 else "ordinary"
need(observer in ("ordinary", "linked-exact"), USAGE)
need(not out.is_relative_to(repo), "build directory must be outside clone")
source = repo / "reference/ocaml/run.py"
need(source.is_file(), "reference/ocaml/run.py is missing: run this script inside a clone")
sys.dont_write_bytecode = True
r = runpy.run_path(str(source))
resource.setrlimit(resource.RLIMIT_AS, (1 << 30, 1 << 30))
resource.setrlimit(resource.RLIMIT_FSIZE, (64_000_000, 64_000_000))
if mode == "build":
    need(shutil.which("ocamlopt") and shutil.which("gcc"), "ocamlopt or gcc is missing: install OCaml and GCC first")
    need(not out.exists(), "build directory already exists: choose another name"); out.mkdir()
    locks = r["lock_entries"](r["SOURCE_LOCK"] + r["SWITCH_LOCKS"]["regular"], 18)
    for p, want in locks.items():
        raw = "probe_switch_regular.ml" if p.name == "probe_switch.ml" else p
        need(r["binding"](source.parent / "src" / raw, p.as_posix()) == want, f"raw source mismatch: {p}")
    for n in r["stage_sources"](out, False, locks):
        want = r["expected_binding"](n, r["REGULAR_SOURCES"][n]) if n in r["REGULAR_SOURCES"] else locks[P(n)]
        need(r["binding"](out / n, n) == want, f"staged source mismatch: {n}")
    (out / "compat.ml").write_text("""module List = struct
include Stdlib.List
let find_index f l = let rec go i = function [] -> None | x::r -> if f x then Some i else go (i+1) r in go 0 l
let filter_mapi f l = let rec go i a = function [] -> rev a | x::r -> go (i+1) (match f i x with None -> a | Some y -> y::a) r in go 0 [] l
end
""")
    def cc(*args): subprocess.run(["ocamlopt", *args], cwd=out, check=True, timeout=120)
    subprocess.run(["ocamlopt", "-version"], check=True); cc("-c", "compat.ml")
    for m in r["MODULES"]:
        if (out / (m+".mli")).exists(): cc("-open", "Compat", "-c", m+".mli")
        cc("-open", "Compat", "-c", m+".ml")
    cc("-o", "evaluator", "compat.cmx", *(m+".cmx" for m in r["MODULES"]))
    print("Built the evaluator in", out); sys.exit(0)
need((out/"evaluator").is_file(), f"there is no evaluator in {out}: run build first")
if mode == "run":
    need(P(extra[0]).is_file(), f"there is no file {extra[0]}")
    data = P(extra[0]).read_bytes()
    try: doc = json.loads(data); key = doc.get("fixture_key") or doc["batch"]+"/"+doc["start"]
    except (ValueError, KeyError, TypeError, AttributeError): key = "start/unread"   # the evaluator names the fault
    else: key += "/"+doc["reading"] if "reading" in doc else ""
    record, fresh = out / "record.jsonl", out / "record.new"   # a refused run leaves the old record alone
    with open(fresh, "wb") as f:
        try: p = subprocess.run([str(out/"evaluator"), key, observer, "program-stdin", str(len(data))], input=data, stdout=f, stderr=subprocess.PIPE, timeout=60)
        except subprocess.TimeoutExpired: raise SystemExit("No answer: the run took more than 60 s and was ended from outside. Grant less work, or a smaller input.")
    if p.returncode < 0: fresh.unlink(); raise SystemExit(f"No answer: the run was ended from outside by signal {-p.returncode}. Its record may have grown past 64 MB. Grant less work, or a smaller input.")
    if p.returncode not in (0, 2): fresh.unlink(); raise SystemExit(f"No answer: the evaluator broke off with exit code {p.returncode}. {p.stderr.decode(errors='replace').strip()}".strip())
    if p.returncode: fresh.unlink(); print("Refused:", p.stderr.decode(errors="replace").strip(), file=sys.stderr); sys.exit(p.returncode)
    fresh.replace(record)
    rows = [json.loads(line) for line in record.read_text(encoding="utf-8").splitlines()]
    last, paid = rows[-1], next((x["committed_pair"] for x in reversed(rows) if "committed_pair" in x), [0, 0])
    if last["kind"] == "pre-entry": print("Refused before the run:", last["report"]["cause"], "at", json.dumps(last["report"]["locus"], ensure_ascii=False))
    else:
        end = last["projection"]
        if "result" in end: print("Result:", end["result"])
        elif end.get("stop", {}).get("axis") in ("work", "construction"): print("Stopped:", end["stop"]["axis"], "ran out at", next((x["site"] for x in reversed(rows) if "deficits" in x), "the start"))
        elif "failure" in end: print("No rule fits:", json.dumps(end["failure"], ensure_ascii=False))
        else: print("Ended:", json.dumps(end, ensure_ascii=False))
        print(f"Paid in all: {paid[0]} work and {paid[1]} construction.")
    print(f"Record: {record} ({len(rows)} lines)"); sys.exit(0)
refusals = r["REFUSALS"]   # the starts that must be refused, each with its message
def capture(name, observer, args):
    data = bytes.fromhex(args[1]) if args[0] == "program" and len(args[1]) >= 120000 else None
    if data is not None: args = ["program-stdin", str(len(data))]
    with tempfile.TemporaryFile() as f, tempfile.TemporaryFile() as err:
        p = subprocess.run([str(out/"evaluator"), name, observer, *args], input=data, stdout=f, stderr=err, timeout=12)
        f.seek(0); b = f.read(8_000_001); err.seek(0); said = err.read(8_000_001)
        want = refusals.get(name)
        need(p.returncode == (0 if want is None else 2), f"{name}/{observer}: evaluator exit {p.returncode}")
        need(len(b) <= 8_000_000 and said.rstrip(b"\r\n") == (want or b"") and not (want and b), f"{name}: output limit or diagnostics")
    return b
for suite, (gen, count) in r["SUITES"].items():
    t=time.monotonic(); runs=[(n,o,a) for n,os_,*a in gen({}) for o in os_]
    need(len(runs)==count and len({(n,o) for n,o,a in runs})==count, f"{suite}: incorrect plan")
    b=b"".join(capture(n,o,a) for n,o,a in runs); actual=(len(b),hashlib.sha256(b).hexdigest())
    need(actual==r["REFERENCE_RECORDS"][suite][None], f"{suite}: expected {r['REFERENCE_RECORDS'][suite][None]}, got {actual}")
    print(suite, count, *actual, f"{time.monotonic()-t:.3f}s", "PASS", flush=True)
