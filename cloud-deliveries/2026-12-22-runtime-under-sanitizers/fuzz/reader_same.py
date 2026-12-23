"""The same made documents to the runtime from different compilers and levels: every answer and every output byte must be equal.
  python reader_same.py EDITION SECONDS [seed] [planted]     planted: the clang-O3 build prints one digit wrong, so the comparison must fail"""
import random, struct, subprocess, sys, time
import build
import lab
import reader_gen

CONFIGS = ("gcc-plain", "gcc-O2", "clang-O3", "gcc-asan")


def main():
    edition, seconds, seed = int(sys.argv[1]), float(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else "1"
    plant = [("m1_records.c", "do { text[--i] = (char)('0' + n % 10); n /= 10; } while (n);", "do { text[--i] = (char)('0' + (n==977?8:n % 10)); n /= 10; } while (n);")] if "planted" in sys.argv else []
    programs = [build.reader(edition, c, plant if c == "clang-O3" else ()) for c in CONFIGS]
    source = reader_gen.documents(edition, random.Random(f"same {seed} {edition}"))
    reader_gen.info(edition)
    t0, n, size, bad = time.time(), 0, 0, False
    while time.time() - t0 < seconds and not bad:
        docs = [next(source)[1] for _ in range(300)]
        data = b"".join(struct.pack("<I", len(s)) + s for s in docs)
        outs = [subprocess.run([p, "copy"], input=data, capture_output=True, env=lab.ENV) for p in programs]
        n += len(docs); size += len(outs[0].stdout)
        bad = any(o.stdout != outs[0].stdout or o.returncode or o.stderr for o in outs)
    print(f"E{edition} seed {seed}: {n} documents, {size} bytes of answers, {' '.join(CONFIGS)}: {'DIFFERENT' if bad else 'equal'}, {time.time()-t0:.0f} s", flush=True)
    sys.exit(bad)


if __name__ == "__main__":
    main()
