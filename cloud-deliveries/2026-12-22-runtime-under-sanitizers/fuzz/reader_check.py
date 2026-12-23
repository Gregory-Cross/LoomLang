"""The reader's answers on made documents against reader_gen.expected, and every output line as JSON.

  python reader_check.py EDITION CONFIG SECONDS [--seed N] [--mode development] [--refuse] [--processes N]
--refuse: each allocation of each run is refused once (at most 400 a run). --processes N: N documents as whole processes, images of ../tools/lab.py."""
import argparse, collections, json, random, re, struct, subprocess, sys, time
import build
import lab
import reader_gen

STATUS = {0: "ok", 2: "report", 3: "invalid", 4: "incomplete", 6: "done"}
EXIT = {2: 0, 6: 0, 3: 2, 4: 3}


# What a run can say besides nothing. Any other text is an inner fault of the runtime.
SAID = re.compile(r"|the start has \d+ pre-entry faults; the pages fix no order among them, so no report is defined|record transport|projection bytes|record bytes"
                  r"|the walk of the admitted roots reached its bound of 100000 entries|a scheduled stop in E3 is not supported yet"
                  r"|analysis as a live primitive operand at .*|a case number beyond a machine word")


def judged(want, status, why):
    if want[0] == "envelope":
        return why == "envelope" and status == 3
    if want[0] == "image or offer":
        return why == "image or offer" and status == 3
    if want[0] == "catalogue":
        return status == 3 and why in want[1]
    if want[0] == "run, but a literal has no entry":  # E1 only: it is met in the run
        return SAID.fullmatch(why) is not None or why.startswith("empty read source t")
    return SAID.fullmatch(why) is not None


def kind(why):
    return why if not why.startswith("the start has") else "more than one pre-entry fault"


def batch(program, edition, docs, refuse, counts, writes=2000):
    done = subprocess.run([program, "refuse" if refuse else "copy", str(writes)], input=b"".join(struct.pack("<I", len(s)) + s for _, s in docs), capture_output=True, env=dict(lab.ENV, MSAN_OPTIONS="exitcode=97:allocator_may_return_null=1"), timeout=3000)
    at, bad = 0, []
    out = done.stdout
    for n, (k, s) in enumerate(docs):
        end = out.find(b"\n", at)
        if end < 0:
            return [("the program ended", done.returncode, done.stderr.decode(errors="replace")[:3000], s)]
        current, status, code, wrote, allocations, size, why = out[at:end].decode().split(" ", 6)
        body = out[end + 1:end + 1 + int(size)]; at = end + 1 + int(size)
        status = int(status)
        subject = [i for i, p in enumerate(reader_gen.info(edition)) if p["base"].get("subject").encode() in s]
        want = reader_gen.expected(edition, s, subject[0] if subject else 0)
        counts[(want[0], STATUS.get(status, status), kind(why))] += 1
        if not judged(want, status, why):
            bad.append(("another answer", want, status, why, s))
        if int(code) != EXIT.get(status):
            bad.append(("main and its body differ", status, code, why, s))
        if not refuse and why != "record transport":
            try:
                if body and not body.endswith(b"\n"):
                    raise ValueError("no line end")
                for line in body.split(b"\n")[:-1]:
                    json.loads(line.decode("utf-8"))
                counts["lines of output that are JSON"] += body.count(b"\n")
            except ValueError as e:
                bad.append(("output", str(e), body[:300], s))
    if done.returncode or done.stderr:
        bad.append(("exit", done.returncode, done.stderr.decode(errors="replace")[:3000], None))
    return bad


def processes(edition, config, seed, count, counts, mode):
    r, bad = random.Random(f"{seed} processes {edition}"), []
    raws = [raw for _, raw in build.programs(edition)]
    images = [lab.build(raw, config, mode)[0] for raw in raws]
    for _, (k, s) in zip(range(count), reader_gen.documents(edition, r)):
        got = lab.run(images[k], s + b"\n", timeout=100)
        want = reader_gen.expected(edition, s, k)
        if got[0] in ("long", "timeout") and want[0].startswith("run") and not any(m in got[2] for m in lab.MARKS):
            counts[(want[0], "cut by lab.run", got[0])] += 1  # a loop with a large grant
            continue
        v = lab.verdict(got)
        if v and v.startswith("inner fault"):
            v = None  # `judged` knows better which text can be
        said = got[2].decode(errors="replace").strip().removeprefix("m1 child: ")
        if v == "no live record" and not any(m in got[2] for m in lab.MARKS):
            t = reader_gen.tree(edition, s)  # live.c sends no record that is longer than its 4096 bytes
            if t and len(json.dumps(t[0].get("observer") or "")) + len(json.dumps(t[0].get("subject") or "")) > 3000:
                v = None
        counts[(want[0], "exit", got[0], kind(said))] += 1
        said = "envelope" if said == "invalid M1-offer-1 envelope" or said.startswith("expected one") else said
        if v or not judged(want, {2: 3, 3: 4, 0: 6}.get(got[0]), said):
            bad.append((v, want, got[0], said, s))
    return bad


def main():
    a = argparse.ArgumentParser(); a.add_argument("edition", type=int); a.add_argument("config"); a.add_argument("seconds", type=float)
    a.add_argument("--seed", type=int, default=1); a.add_argument("--mode", default="production"); a.add_argument("--refuse", action="store_true")
    a.add_argument("--processes", type=int, default=0); a.add_argument("--full", action="store_true")
    a = a.parse_args()
    counts, bad, t0, n = collections.Counter(), [], time.time(), 0
    if a.processes:
        bad = processes(a.edition, a.config, a.seed, a.processes, counts, a.mode); n = a.processes
    else:
        program = build.reader(a.edition, a.config, mode=a.mode)
        source = reader_gen.documents(a.edition, random.Random(f"{a.seed} {a.edition}"))
        reader_gen.info(a.edition)
        t0 = time.time()
        while time.time() - t0 < a.seconds and not bad:
            docs = [next(source) for _ in range(40 if a.refuse else 400)]
            n += len(docs)
            bad = batch(program, a.edition, docs, a.refuse, counts, 100 if a.refuse else 2000)
    print(f"E{a.edition} {a.config} {a.mode} seed={a.seed} refuse={a.refuse} processes={bool(a.processes)}: {n} documents, {len(bad)} faults, {time.time()-t0:.0f} s", flush=True)
    for k, c in sorted(counts.items(), key=str):
        print("  ", c, k if type(k) is str else " | ".join(map(str, k)))
    for b in bad[:8]:
        print("FAULT", *(x if not isinstance(x, bytes) or a.full else x[:1500] for x in b))
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
