"""Where the CPU time goes: python3 -B shares.py EVALUATOR NEW_FOLDER RUNS NAME=START=PROGRAM...    A sampler (prof.c) in either side; the record goes to a counting pipe.
Each sample is an address, given to its function by nm; the functions fall into the groups below by name. The sampler sees CPU time only, at the ticks of the kernel."""
import bisect, collections, json, os, pathlib, re, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import again
evaluator, out, runs, *jobs = sys.argv[1:]; out = pathlib.Path(out).resolve(); out.mkdir(); tree = os.environ["LOOM_TREE"]
subprocess.run(["gcc", "-O2", "-shared", "-fPIC", str(pathlib.Path(__file__).parent / "prof.c"), "-o", str(out / "prof.so")], check=True)
popen = subprocess.Popen
GROUPS = dict(compiled=[("numbers into decimal digits, for the record", r"^m1_nat_decimal$"), ("arithmetic", r"nat_|columns|a4_price|a1_price|limb$|^word$|padded|apply|write_kept|width|m1_nat|round|sweep|divide|quotient"), ("handing over", r"^write\b|^__write|WriteFile|a1_transport"), ("text of the record", r"^(append|put|string|integer|remaining|publication|division_publication|pending|context|amount|a1_record|event_step|waits|quote|a1_cut|a1_entered|a1_selected|a1_matched|a1_project|finish_line|reference|a4_\w*publication\w*)$"), ("libc: copying, lengths, memory", r"GLIBC|^_init$"), ("the rest: accounts, holders, calls", r".")],
              evaluator=[("arithmetic", r"camlNat"), ("output", r"write|flush|output"), ("garbage", r"caml_(oldify|major|minor|alloc|gc|call_gc|sweep|mark|empty|darken|garbage|scan|modify|init)|mark_slice|sweep_slice|pool_|do_some|oldify"), ("record", r".")])
def symbols(path):
    rows = sorted((int(a, 16), n) for a, t, n in (l.split()[:3] for l in subprocess.run(["nm", "-D" if ".so" in path else "--defined-only", path], capture_output=True, text=True).stdout.splitlines() if len(l.split()) >= 3) if t in "tTwWiuV")
    return [a for a, _ in rows], [n for _, n in rows]
for job in jobs:
    name, start, program = job.split("=")
    for side in os.environ.get("SIDES", "compiled evaluator").split():
        log = out / (name + "." + side); again.subprocess.Popen = lambda c, env=None, **k: popen(c, env=dict(env or {}, LD_PRELOAD=str(out / "prof.so"), PROF_OUT=str(log)), **k)
        times = [again.one(side, program if side == "compiled" else evaluator, tree, start, "ordinary", "count")["cpu_s"] for _ in range(int(runs) if side == "compiled" else 1)]
        again.subprocess.Popen = popen; count, maps, table = collections.Counter(), [], {}
        for l in open(log):
            if l.startswith("M "):
                f = l[2:].split()
                if f[2] == "0" * 8 and f[-1].startswith("/") and len(f) > 5: maps.append((int(f[0].split("-")[0], 16), f[-1]))
                continue
            if not maps: continue
            at = int(l, 16); live = maps[-60:]; base, path = max((m for m in live if m[0] <= at), default=(0, None)); 
            if not path: count["?"] += 1; continue
            if path not in table: table[path] = symbols(path)
            a, n = table[path]; x = at - (base if a and a[0] < 0x400000 or ".so" in path else 0); k = bisect.bisect(a, x) - 1; count[n[k] if k >= 0 else "?"] += 1
        total = sum(count.values()); share = collections.Counter()
        for f, k in count.items(): share[next(g for g, r in GROUPS[side] if re.search(r, f))] += k
        print(name, side, "cpu %.3f" % (sum(times) / len(times)), "samples", total, {g: "%.0f%%" % (100 * k / total) for g, k in share.most_common()}, "| top:", [(f, "%.0f%%" % (100 * k / total)) for f, k in count.most_common(14)], flush=True)
