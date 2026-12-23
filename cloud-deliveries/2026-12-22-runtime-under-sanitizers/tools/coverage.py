"""Which lines of the runtime did the runs in the build gcc-cov reach?  First run the parts with CONFIG gcc-cov, then: python coverage.py
A line counts as reached if it was in any edition, mode or image. Prints the shares and each line that nothing reached."""
import collections, gzip, json, subprocess
import lab


def main():
    hits, branches, text = collections.defaultdict(lambda: collections.defaultdict(int)), collections.defaultdict(dict), {}
    for folder in sorted((lab.SCRATCH / "objects").iterdir()):
        notes = [p for p in folder.glob("*.gcda") if p.stem != "shim"]
        if not notes:
            continue
        subprocess.run(["gcov", "-b", "--json-format", *[p.name for p in notes]], cwd=folder, capture_output=True, check=True)
        for z in folder.glob("*.gcov.json.gz"):
            for f in json.loads(gzip.open(z).read())["files"]:
                name = f["file"].rsplit("/", 1)[-1]
                if name.startswith(("std", "shim")) or f["file"].startswith("/usr"):
                    continue
                lines = (folder / name).read_text().splitlines()
                for l in f["lines"]:
                    key = lines[l["line_number"] - 1].strip()  # by text: the bundle puts another prefix before each edition
                    hits[name][key] += l["count"]
                    for k, b in enumerate(l["branches"]):
                        old = branches[name].get((key, len(l["branches"]), k), 0)
                        branches[name][key, len(l["branches"]), k] = old + b["count"]
            z.unlink()
    for name in sorted(hits):
        missing = [k for k, n in hits[name].items() if not n]
        b = branches[name]
        print(f"{name}: {len(hits[name]) - len(missing)} of {len(hits[name])} lines, {sum(n > 0 for n in b.values())} of {len(b)} branches")
        for k in missing:
            print("    never:", k[:170])


main()
