"""Lines of child.c, m1_nat.c, a1_nat.c, a1_runtime.c and a1_records.c that the campaign's inputs run.  python cover.py [made documents for each edition]

The inputs: the corpus that reader_fuzz.py has left, made documents, and (for the two files of numbers) 20000 cases of nat_check.py. With each
allocation refused once for one document in ten. Prints for each edition the share of lines, and each line that nothing ran."""
import json, random, shutil, struct, subprocess, sys
import build
import lab
import nat_check
import reader_gen

FILES = {"child.c": "child.c", "m1_nat.c": "m1_nat.c", "m1_admission.c": "a1_nat.c", "m1_runtime.c": "a1_runtime.c", "m1_records.c": "a1_records.c"}
COV, DATA = (shutil.which(n) or shutil.which(n + "-18") for n in ("llvm-cov", "llvm-profdata"))


def lines(program, profiles):
    merged = program.parent / "all.profdata"
    lab.call([DATA, "merge", "-sparse", *profiles, "-o", merged])
    text = subprocess.run([COV, "export", program, f"-instr-profile={merged}", "-format=lcov"], capture_output=True, check=True).stdout.decode()
    out, name = {}, None
    for l in text.splitlines():
        if l.startswith("SF:"): name = l.rsplit("/", 1)[1]
        elif l.startswith("DA:"):
            n, c = map(int, l[3:].split(",")[:2])
            out.setdefault(name, {})[n] = max(out.get(name, {}).get(n, 0), c)
    return out


def main():
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
    r = random.Random(1)
    cases = [q for source in (nat_check.pairs(r), nat_check.texts(r), nat_check.prices(r)) for _, (q, _) in zip(range(7000), source)]
    p = build.nat("coverage")
    subprocess.run([p], input="\n".join(cases).encode() + b"\n", capture_output=True, env=dict(lab.ENV, LLVM_PROFILE_FILE=str(p.parent / "nat.profraw")), check=True)
    nat = lines(p, [p.parent / "nat.profraw"])
    for f in ("m1_nat.c", "m1_admission.c"):
        report("numbers", p, f, nat[f])
    for e in (1, 2, 3):
        p = build.reader(e, "coverage")
        source = reader_gen.documents(e, random.Random(e))
        docs = [next(source)[1] for _ in range(count)] + [f.read_bytes() for f in sorted((build.OUT / f"corpus-E{e}").glob("*"))]
        profiles = []
        for how, some in (("copy", docs), ("refuse", docs[::10])):
            profiles.append(p.parent / f"{how}.profraw")
            subprocess.run([p, how, "300"], input=b"".join(struct.pack("<I", len(s)) + s for s in some), capture_output=True, env=dict(lab.ENV, LLVM_PROFILE_FILE=str(profiles[-1])), check=True)
        seen = lines(p, profiles)
        for f in FILES:
            report(f"E{e}, {len(docs)} documents", p, f, seen[f])


def report(what, program, f, seen):
    source = (program.parent / f).read_text().split("\n")
    missed = [n for n, c in sorted(seen.items()) if not c and source[n - 1].strip() not in ("}", "")]
    print(f"{what} | {FILES[f]} | {sum(c > 0 for c in seen.values())} of {len(seen)} lines")
    for n in missed:
        print("      not run:", source[n - 1].strip()[:150])


if __name__ == "__main__":
    main()
