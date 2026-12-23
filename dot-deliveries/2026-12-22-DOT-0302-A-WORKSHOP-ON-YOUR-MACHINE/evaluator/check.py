"""Independent Linux capture wrapper, not the Windows installed runner."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import resource
import subprocess
import tempfile
import time
from collections import Counter
from prepare import module, PIN

CAP = 8_000_000
MEM = 1024 * 1024 * 1024
OBSERVERS = ("ordinary", "linked-exact")


def digest(b):
    return hashlib.sha256(b).hexdigest()


def child_limits():
    resource.setrlimit(resource.RLIMIT_AS, (MEM, MEM))
    resource.setrlimit(resource.RLIMIT_FSIZE, (CAP + 1, CAP + 1))


def capture(argv, data=None):
    start = time.monotonic()
    with tempfile.TemporaryFile() as stdout, tempfile.TemporaryFile() as stderr:
        exit_code, error = None, None
        try:
            kw = {"stdin": subprocess.DEVNULL} if data is None else {"input": data}
            p = subprocess.run(argv, stdout=stdout, stderr=stderr, timeout=12,
                               check=False, preexec_fn=child_limits, **kw)
            exit_code = p.returncode
        except subprocess.TimeoutExpired:
            error = "timeout"
        except OSError as exc:
            error = "launch-error:" + exc.strerror
        stdout.seek(0)
        stderr.seek(0)
        body, diagnostic = stdout.read(CAP+1), stderr.read(CAP+1)
        if len(body) > CAP or len(diagnostic) > CAP:
            error = "stream-byte-limit"
        elif exit_code is not None and exit_code < 0:
            error = f"signal:{-exit_code}"
    return dict(exit=exit_code, incomplete=error, wall_s=round(time.monotonic()-start, 5),
                canonical_bytes=len(body), canonical_sha256=digest(body),
                diagnostic_bytes=len(diagnostic), diagnostic_sha256=digest(diagnostic)), body, diagnostic


def lines(data):
    return [json.loads(line) for line in data.splitlines()]


def key(doc):
    k = doc.get("fixture_key", doc["batch"] + "/" + doc["start"])
    return k + ("/" + doc["reading"] if "reading" in doc else "")


def run_document(exe, data, observer):
    doc = json.loads(data)
    return capture([str(exe), key(doc), observer, "program-stdin", str(len(data))], data)


def observation(rows, status):
    event_rows = [r for r in rows if r["kind"] == "private-event"]
    projection_rows = [r for r in rows if r["kind"] == "public-projection"]
    pre = [r for r in rows if r["kind"] == "pre-entry"]
    paid = [sum(r["event_debit"][i] for r in event_rows) for i in (0,1)]
    count = sum(r["committed_prefix_after"] - r["committed_prefix_before"] for r in event_rows)
    cumulative = event_rows[-1]["committed_pair"] if event_rows else [0,0]
    if status["incomplete"] is not None:
        end, result, linked = "incomplete", None, None
    elif status["exit"] == 2 and not rows:
        end, result, linked = "tool-error", None, None
    elif status["exit"] != 0:
        end, result, linked = "unexpected-exit", None, None
    elif len(pre) == 1 and not event_rows and not projection_rows:
        end, result, linked = "pre-entry", None, None
    elif len(projection_rows) == 1:
        projection = projection_rows[0]["projection"]
        if "result" in projection:
            end, result = "return", projection["result"]
        elif "failure" in projection:
            end = "failure"
            failure = projection["failure"]
            result = dict(held=failure["held"], **failure["payload"])
        elif "stop" in projection:
            stop = projection["stop"]
            end, result = stop.get("axis", "host"), None
            end = {"W":"work","C":"construction"}.get(end, end)
        else:
            end, result = "unknown", None
        linked = [projection["selected_debit"], projection["available"]] if "selected_debit" in projection else None
    else:
        end, result, linked = "unknown", None, None
    last = None
    if event_rows:
        row = event_rows[-1]
        # Quote/request is a witness field, not a rederived price.
        quote = next((f for f in row.get("fragments", []) if f.get("phase")=="Quote"), {})
        last = dict(site=[row["definition"],row["occurrence"],row["visit"]],
                    event=row["event"], request=quote.get("requested"),
                    prefix=[a-b for a,b in zip(row["committed_pair"],row["event_debit"])],
                    terminal=row.get("terminal"))
    return dict(outcome=end, result=result, paid=paid, paid_events=count,
                event_rows=len(event_rows), linked=linked, last=last,
                sum_agrees_with_cumulative=paid==cumulative)


def run_suites(prepared, exe, out):
    run = module(prepared/"public/reference/ocaml/run.py")
    summary, failures = [], []
    for suite,(gen,expected_runs) in run.SUITES.items():
        fixtures = {}
        plan = [(name, observer, arguments) for name,allowed,*arguments in gen(fixtures) for observer in allowed]
        assert len(plan)==expected_runs and len({(n,o) for n,o,a in plan})==expected_runs
        start = time.monotonic()
        counts = Counter()
        capture_rows = []
        with (out/(suite+".jsonl")).open("xb") as f, (out/(suite+".stderr")).open("xb") as d:
            for name,observer,args in plan:
                # Identical Windows-runner argv components. Large Linux program argv may safely
                # use the documented byte-identical stdin adapter only if needed.
                stdin = None
                if len(args)==2 and args[0]=="program" and len(args[1])>=120000:
                    stdin = bytes.fromhex(args[1])
                    args = ["program-stdin",str(len(stdin))]
                status, body, diagnostic = capture([str(exe),name,observer,*args], stdin)
                f.write(body)
                d.write(diagnostic)
                r = dict(name=name, observer=observer, **status)
                try:
                    parsed = lines(body)
                    counts.update(x["kind"] for x in parsed)
                    r["records"] = len(parsed)
                except (ValueError,KeyError,TypeError):
                    r["parse_error"]=True
                if status["incomplete"] or status["exit"] != 0 or diagnostic or r.get("parse_error"):
                    failures.append(dict(suite=suite,**r,stderr=diagnostic[:1000].decode("utf-8", "replace")))
                capture_rows.append(r)
        actual = (out/(suite+".jsonl")).read_bytes()
        diagnostics = (out/(suite+".stderr")).read_bytes()
        expect_bytes, expect_sha = run.REFERENCE_RECORDS[suite][None]
        row = dict(suite=suite, runs=len(plan), actual_bytes=len(actual), actual_sha256=digest(actual),
                   expected_bytes=expect_bytes, expected_sha256=expect_sha,
                   raw_identity_matches=(len(actual),digest(actual))==(expect_bytes,expect_sha),
                   diagnostic_bytes=len(diagnostics), diagnostic_sha256=digest(diagnostics),
                   counts=dict(counts), wall_s=round(time.monotonic()-start,3),
                   incomplete=sum(bool(x["incomplete"]) for x in capture_rows),
                   nonzero=sum(x["exit"]!=0 for x in capture_rows))
        summary.append(row)
        (out/(suite+"-runs.json")).write_text(json.dumps(capture_rows,indent=2)+"\n")
        print(json.dumps(row),flush=True)
    return dict(suites=summary, anomalies=failures)


def check_expected(row, expected, observer, derived):
    mismatches={}
    def cmp(field,actual,want):
        if actual!=want:
            mismatches[field]={"actual":actual,"expected":want}
    end = expected["status"] if derived else expected["outcome"]
    end={"W":"work","C":"construction"}.get(end,end)
    cmp("outcome", row["outcome"], end)
    cmp("paid", row["paid"], expected["paid"])
    cmp("cumulative_coherence", row["sum_agrees_with_cumulative"], True)
    if not derived or end=="return":
        cmp("result",row["result"],expected["result"])
    if observer=="linked-exact":
        cmp("linked",row["linked"],expected["linked"])
    if derived:
        cmp("event_rows",row["event_rows"],expected["count"])
        if row["last"] is not None:
            cmp("last.site",row["last"]["site"],expected["last"]["site"])
            cmp("last.prefix",row["last"]["prefix"],expected["last"]["prefix"])
            cmp("last.request",row["last"]["request"],expected["last"]["request"])
        else:
            mismatches["last"]={"actual":None,"expected":expected["last"]}
    return mismatches


def run_checks(prepared, exe, out):
    root = prepared/"public/compiler/m2/editions/E3"
    checks=json.loads((root/"checks.json").read_bytes())
    results=[]
    for derived,rows in [(False,checks["examples"]),(True,checks["derived_predictions"])]:
        for name,expected in rows.items():
            file = root/("derived/"+name+".json" if derived else expected["file"])
            data=file.read_bytes()
            if not derived:
                assert len(data)==expected["bytes"] and digest(data)==expected["sha256"]
            for observer in OBSERVERS:
                status,body,diag=run_document(exe,data,observer)
                filename=f"{name}-{observer}.jsonl"
                (out/filename).write_bytes(body)
                try:
                    actual=observation(lines(body),status)
                    mismatches=check_expected(actual,expected,observer,derived)
                except (ValueError,KeyError,TypeError) as exc:
                    actual={}
                    mismatches={"parse_error":str(exc)}
                if status["incomplete"] is not None:
                    mismatches["incomplete"]=status["incomplete"]
                result=dict(name=name,derived=derived,observer=observer,input_sha256=digest(data),
                            **status,actual=actual,mismatches=mismatches)
                if diag:
                    result["stderr"]=diag[:1000].decode("utf-8","replace")
                results.append(result)
    return dict(runs=len(results),mismatch_runs=sum(bool(x["mismatches"]) for x in results),
                mismatches=[x for x in results if x["mismatches"]],rows=results)


def folder(exe, folder, out):
    if folder.is_symlink() or any(p.lower() in ("withheld","answers") or p.lower().startswith("ebp2-") for p in folder.parts):
        raise ValueError("restricted input")
    print("file\tobserver\tending\tresult_json\tW\tC\tpaid_events\tsha256")
    for path in sorted(folder.glob("*.json")):
        if path.is_symlink() or path.name.lower().startswith("ebp2-"):
            raise ValueError("restricted input")
        data=path.read_bytes()
        for observer in OBSERVERS:
            status,body,diag=run_document(exe,data,observer)
            (out/(path.stem+"-"+observer+".jsonl")).write_bytes(body)
            actual=observation(lines(body),status)
            print("\t".join(str(x) for x in (path.name,observer,actual["outcome"],json.dumps(actual["result"],ensure_ascii=False),
                                             *actual["paid"],actual["paid_events"],status["canonical_sha256"])))


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("mode", choices=("suites","checks","folder"))
    ap.add_argument("--prepared",type=Path)
    ap.add_argument("--exe",type=Path,required=True)
    ap.add_argument("--out",type=Path,required=True)
    ap.add_argument("--folder",type=Path)
    args=ap.parse_args()
    args.out.mkdir()
    exe=args.exe.resolve(strict=True)
    if args.mode=="folder":
        folder(exe,args.folder,args.out)
        return
    result=(run_suites if args.mode=="suites" else run_checks)(args.prepared,exe,args.out)
    rss=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    result["max_child_rss_KiB"]=rss
    (args.out/"result.json").write_text(json.dumps(result,indent=2)+"\n")
    if args.mode=="checks":
        print(json.dumps({k:v for k,v in result.items() if k not in ("rows","mismatches")}),flush=True)


if __name__=="__main__":
    main()
