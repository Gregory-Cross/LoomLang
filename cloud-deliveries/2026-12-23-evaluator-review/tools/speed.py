"""speed.py PART : user+system seconds, lowest of 3 (1 for the slowest), largest memory, old against new image. Nothing else may run beside it."""
import hashlib, json, os, resource, subprocess, sys, time
S = "SCRATCH"; sys.path.insert(0, S + "/w"); import far_docs as D
def run(img, d, rounds, cap=None):
    raw = json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode(); best = 1e9
    for _ in range(rounds):
        r0 = resource.getrusage(resource.RUSAGE_CHILDREN); h = hashlib.sha256(); n = 0
        p = subprocess.Popen(["/usr/bin/env", img, d["batch"] + "/" + d["start"], "ordinary", "program-stdin", str(len(raw))], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, preexec_fn=(lambda: resource.setrlimit(resource.RLIMIT_AS, (cap, cap))) if cap else None)
        p.stdin.write(raw); p.stdin.close()
        while b := p.stdout.read(1 << 20): h.update(b); n += len(b)
        err = p.stderr.read()[:100]; _, st, ru = os.wait4(p.pid, 0); best = min(best, ru.ru_utime + ru.ru_stime)
    return best, ru.ru_maxrss // 1024, os.waitstatus_to_exitcode(st), n, h.hexdigest()[:10], err
part = sys.argv[1]
for name, d, rounds, cap in D.docs(part):
    rows = [run("%s/im/%s-regular-%s/ref" % (S, t, v), d, rounds, cap) for t, v in D.IMAGES[part]]
    print("%-34s %9d B %s" % (name, rows[0][3], "same record" if len({r[2:5] for r in rows}) == 1 else "DIFFERENT " + str([r[2:] for r in rows])), " ".join("| %s-%s %6.2f s %4d MB" % (t, v, r[0], r[1]) for (t, v), r in zip(D.IMAGES[part], rows)), flush=True)
