"""storage.py fail|sanitize : with the environment of compare.py, on programs of draw.py with calls that are handed over.
fail: the K-th request for memory of an image gives nothing, for every K. The run must end by itself, print whole lines that are a prefix of the evaluator's
stream up to a stop for memory, and give back every owner and block. sanitize: 60 programs under GCC's address and undefined-behaviour checks."""
import collections, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, os.environ["LOOM_CHECKS"])
import draw, lab                                                                             # noqa: E402
C = r"""#include <stdlib.h>
#include <stdio.h>
void *__real_malloc(size_t),*__real_calloc(size_t,size_t),*__real_realloc(void *,size_t);
static long n,at=-1;
static int no(void) { if (at<0) { const char *e=getenv("FAIL_AT"); at=e?atol(e):0; } return ++n==at; }
void *__wrap_malloc(size_t a) { return no()?NULL:__real_malloc(a); }
void *__wrap_calloc(size_t a,size_t b) { return no()?NULL:__real_calloc(a,b); }
void *__wrap_realloc(void *p,size_t a) { return no()?NULL:__real_realloc(p,a); }
__attribute__((destructor)) static void said(void) { if (getenv("FAIL_SAY")) fprintf(stderr,"requests %ld\n",n); }
"""


def ran(image, offer, **more):
    kept = dict(PATH="/usr/bin", **more)
    rr, rw = os.pipe(); lr, lw = os.pipe()
    p = subprocess.run([str(image)], input=offer, capture_output=True, env=dict(kept, LOOM_M1_READY=str(rw), LOOM_M2_LIVE=str(lw), LOOM_M2_CHALLENGE="0" * 32), pass_fds=(rw, lw), timeout=60)
    os.close(rw); os.close(lw)
    live = os.read(lr, 8192)
    os.close(rr); os.close(lr)
    return p.returncode, p.stdout, p.stderr.decode(), json.loads(live) if live.endswith(b"}\n") else None


def fail(seed):
    count, d = collections.Counter(), draw.make(seed)
    d["grant"], d["context"]["schedule"] = dict(W=10**7, C=10**6), "no-external-interruption"
    data = lab.raw(d)
    lab.CC[:] = [*BASE, str(FOLDER / "wrap.o"), "-Wl,--wrap=malloc,--wrap=calloc,--wrap=realloc"]
    at = FOLDER / ("i%d" % seed); at.mkdir()
    prefix, shared = lab.units(data)
    for n, b in shared.items():
        (at / n).write_bytes(b)
    (at / "program.c").write_bytes(prefix + lab.text(data))
    subprocess.run([*BASE, "-I", at, "-I", lab.HERE / "shim", *sorted(at.glob("*.c")), lab.HERE / "shim/shim.c", *lab.CC[len(BASE):], "-o", at / "image"], check=True)
    offer, good = lab.a1_emit.prepare(data, "ordinary")[1], lab.reference(data, "ordinary")[1]
    total = int(ran(at / "image", offer, FAIL_SAY="1")[2].split()[-1])
    for k in range(1, total + 1, max(1, total // 400)):
        code, out, words, live = ran(at / "image", offer, FAIL_AT=str(k))
        lines, whole = out.splitlines(True), good.splitlines(True)
        same = next((i for i, (a, b) in enumerate(zip(lines, whole)) if a != b), min(len(lines), len(whole)))
        stop = all(b'"memory guard"' in x or b'"analysis-subject-cut"' in x or b"public-projection" in x for x in lines[same:])
        clean = live is None and not out or bool(live) and live["evidence"] == "ok" and live["blocks_allocated"] == live["blocks_freed"] and live["final_acquired"] == live["final_released"] and not live["held_before_close"]
        good_end = code in (0, 2, 3, 4) and (not out or out.endswith(b"\n")) and stop and clean and (out == good or code != 0)
        count["exit %s%s" % (code, ", whole record" if out == good else "")] += 1
        if not good_end:
            count["BAD"] += 1
            print("BAD", seed, k, code, words[-200:], same, len(lines), live and {x: live[x] for x in ("blocks_allocated", "blocks_freed", "held_before_close")})
    return count


def sanitize(seed):
    lab.CC[:] = [*BASE, "-g", "-fsanitize=address,undefined", "-fno-sanitize-recover=all"]
    data = lab.raw(draw.make(seed))
    return collections.Counter(lab.judge(data, lab.text(data), mode="development").values())


BASE = list(lab.CC)
FOLDER = lab.WORK / "storage"
if __name__ == "__main__":
    FOLDER.mkdir(parents=True, exist_ok=True)
    (FOLDER / "wrap.c").write_text(C)
    subprocess.run(["gcc", "-c", FOLDER / "wrap.c", "-o", FOLDER / "wrap.o"], check=True)
    seeds = [1, 25, 34, 54, 78, 130] if sys.argv[1] == "fail" else range(2001, 2061)
    if sys.argv[1] == "sanitize":
        sanitize(2000)  # makes the shared objects, once
    with ThreadPoolExecutor(2) as pool:
        total = sum(pool.map(globals()[sys.argv[1]], seeds), collections.Counter())
    print(json.dumps({sys.argv[1]: total, "programs": len(seeds)}))
