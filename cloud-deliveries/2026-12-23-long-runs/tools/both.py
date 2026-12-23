"""both.py START.json|KIND:SIZE [ordinary|linked-exact] : runs the evaluator and the compiled program at the same time, reads both records as
streams, compares them byte for byte and keeps nothing but two digests, two lengths and the last line. Exit 0 if they are equal and both ended
right, 3 if two bytes differ (it says where), 2 if a side ended early or badly. --plant N flips one bit of the compiled side's byte N."""
import hashlib, json, os, subprocess, sys, threading, time
import rig, long_programs as programs


def compare(data, observer="ordinary", plant=None, exe=None, path=None):
    path = path or rig.image(data)
    offer = rig.a1_emit.prepare(data, observer)[1]
    rr, rw = os.pipe(); lr, lw = os.pipe()
    t = time.monotonic()
    e = subprocess.Popen([exe or os.environ["LOOM_EVALUATOR"], rig.key(data), observer, "program-stdin", str(len(data))], env={}, stdin=-1, stdout=-1, stderr=-1, bufsize=0)
    c = subprocess.Popen([path], env=dict(LOOM_M1_READY=str(rw), LOOM_M2_LIVE=str(lw), LOOM_M2_CHALLENGE="0" * 32), stdin=-1, stdout=-1, stderr=-1, bufsize=0, pass_fds=(rw, lw))
    os.close(rw); os.close(lw)

    def feed(p, b):
        try:
            with p.stdin as s:
                v = memoryview(b)
                while v:
                    v = v[s.write(v[:1 << 16]):]
        except BrokenPipeError:
            pass
    said = [[], []]
    work = [threading.Thread(target=feed, args=(p, b), daemon=True) for p, b in ((e, data), (c, offer))]
    work += [threading.Thread(target=lambda p, s: s.append(p.stderr.read()[:300]), args=(p, s), daemon=True) for p, s in ((e, said[0]), (c, said[1]))]
    for w in work:
        w.start()
    held, digest, n, lines, last, differ = [b"", b""], [hashlib.sha256(), hashlib.sha256()], 0, 0, b"", None
    ended = [False, False]
    while differ is None:
        for k, p in enumerate((e, c)):
            while not held[k] and not ended[k]:
                b = p.stdout.read(1 << 20)
                if not b:
                    ended[k] = True
                if k and plant is not None and n <= plant < n + len(b):
                    b = bytearray(b); b[plant - n] ^= 1; b = bytes(b)
                held[k] = b
        m = min(map(len, held))
        if not m:
            break
        a, b = held[0][:m], held[1][:m]
        if a != b:
            i = next(i for i in range(m) if a[i] != b[i])
            differ = dict(byte=n + i, line=lines + a[:i].count(b"\n") + 1, evaluator=repr(a[max(0, i - 30):i + 30]), compiled=repr(b[max(0, i - 30):i + 30]))
            break
        for d in digest:
            d.update(a)
        n += m; lines += a.count(b"\n"); last = (last + a)[-40000:]
        held = [held[0][m:], held[1][m:]]
    if differ:
        e.kill(); c.kill()
    codes = e.wait(), c.wait()
    for w in work:
        w.join(5)
    live = json.loads(os.read(lr, 8192) or b"null") if not differ else None
    os.close(rr); os.close(lr)
    whole = not differ and all(ended) and not any(held) and codes == (0, 0) and last.endswith(b"\n")
    clean = bool(live) and live["evidence"] == "ok" and live["blocks_allocated"] == live["blocks_freed"] and live["final_acquired"] == live["final_released"]
    return dict(verdict="differ" if differ else "equal" if whole and clean else "incomplete", observer=observer, bytes=n, lines=lines, sha256=digest[0].hexdigest(), exits=codes,
                differ=differ, left=[len(h) for h in held], said=[b"".join(s).decode(errors="replace") for s in said], result=last.rstrip(b"\n").rsplit(b"\n", 1)[-1][-260:].decode(errors="replace"),
                seconds=round(time.monotonic() - t, 1), path=str(path))


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    k = a[0].split(":")
    data = programs.raw(programs.make(k[0], int(k[1]), right="no" not in k[2:])) if len(k) > 1 else open(a[0], "rb").read()
    r = compare(data, a[1] if len(a) > 1 else "ordinary", int(sys.argv[sys.argv.index("--plant") + 1]) if "--plant" in sys.argv else None)
    print(json.dumps(dict(start=a[0], **r)))
    sys.exit({"equal": 0, "incomplete": 2, "differ": 3}[r["verdict"]])
