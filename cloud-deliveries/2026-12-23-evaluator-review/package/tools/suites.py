"""The 13 suites of a checkout's run.py on a Linux build, judged by the identities in that run.py.
    python3 -B suites.py TREE IMAGE regular|probe
Records must equal REFERENCE_RECORDS. The probe's standard error must equal its diagnostics; the regular image must say nothing."""
import concurrent.futures as cf, hashlib, importlib.util, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode = True


def main(tree, image, kind):
    spec = importlib.util.spec_from_file_location("runner", Path(tree).resolve() / "reference/ocaml/run.py")
    R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)

    def one(run):
        name, observer, args = run
        data = b""
        if args[0] == "program" and len(args[1]) >= 120000:            # too long for one argument on Linux
            data = bytes.fromhex(args[1]); args = ["program-stdin", str(len(data))]
        p = subprocess.run([str(Path(image).resolve()), name, observer, *args], input=data, capture_output=True, timeout=60, env={})
        refusal, said, fault = R.REFUSALS.get(name), p.stderr, None
        if refusal is not None:
            *before, last = said.splitlines(keepends=True) or [b""]
            if p.returncode != 2 or p.stdout or last.rstrip(b"\r\n") != refusal:
                fault = "%s/%s not refused with its bound words: %r" % (name, observer, last[-200:])
            said = b"".join(before)
        elif p.returncode:
            fault = "%s/%s exit %d %r" % (name, observer, p.returncode, said[-200:])
        return p.stdout, said, fault
    bad = total = 0
    with cf.ThreadPoolExecutor(4) as pool:
        for suite, (starts, count) in R.SUITES.items():
            plan = [(n, o, a) for n, allowed, *a in starts({}) for o in allowed]
            got = list(pool.map(one, plan)); total += len(plan)
            size = lambda i: (sum(len(g[i]) for g in got), hashlib.sha256(b"".join(g[i] for g in got)).hexdigest())
            words = R.PROGRAM_DIAGNOSTICS.get(suite) or R.REFERENCE_DIAGNOSTICS["probe"][None] if kind == "probe" else R.REFERENCE_DIAGNOSTICS["regular"][None]
            faults = [g[2] for g in got if g[2]] + ["%d runs, not %d" % (len(plan), count)] * (len(plan) != count)
            records, spoken = size(0) == R.REFERENCE_RECORDS[suite][None], size(1) == words
            ok = records and spoken and not faults; bad += not ok
            print("%-10s %3d runs  records %s  standard error %s%s" % (suite, len(plan), "equal" if records else "DIFFER", "equal" if spoken else "DIFFERS %d %s" % size(1), "".join("\n   " + f for f in faults[:5])))
    print("%s: %d suites, %d runs, %d suites differ" % ("FAILED" if bad else "PASS", len(R.SUITES), total, bad))
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:4]))
