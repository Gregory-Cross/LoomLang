"""Where unsigned numbers wrap or lose bits, which C allows. A list to read, not a fault: python inventory.py [documents]

The number driver and the reader's batch program, built with clang's unsigned-integer-overflow and implicit-conversion checks, which report and go on."""
import collections, random, re, struct, subprocess, sys
import build
import lab
import nat_check
import reader_gen


def main():
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 1500
    places = collections.Counter()
    def note(err):
        for m in re.finditer(r"([\w.]+\.[ch]):(\d+):\d+: runtime error: (.*)", err.decode(errors="replace")):
            places[(m[1], int(m[2]), re.sub(r"-?\d+", "N", m[3])[:130])] += 1
    r = random.Random(1)
    cases = [q for _, (q, _) in zip(range(4000), nat_check.pairs(r))] + [q for _, (q, _) in zip(range(4000), nat_check.texts(r))] + [q for _, (q, _) in zip(range(4000), nat_check.prices(r))]
    env = dict(lab.ENV, UBSAN_OPTIONS="print_stacktrace=0:halt_on_error=0", ASAN_OPTIONS="")
    note(subprocess.run([build.nat("inventory")], input="\n".join(cases).encode() + b"\n", capture_output=True, env=env).stderr)
    for e in (1, 2, 3):
        program = build.reader(e, "inventory")
        source = reader_gen.documents(e, random.Random(e))
        docs = [next(source)[1] for _ in range(count)]
        note(subprocess.run([program, "copy"], input=b"".join(struct.pack("<I", len(s)) + s for s in docs), capture_output=True, env=env).stderr)
    # The bundle puts the edition's macros before a unit's text, and child.c sees the same: take them off the line number.
    unit = {"m1_admission.c": "a1_nat.c", "m1_runtime.c": "a1_runtime.c", "m1_records.c": "a1_records.c"}
    for (f, line, what), n in sorted(places.items()):
        if not f.startswith(("reader_", "nat_")):
            print(f"{unit.get(f, f)}:{line} (in the bundle) {what} | {n}")


if __name__ == "__main__":
    main()
