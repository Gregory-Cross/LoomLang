"""Cut the final tree into the series. usage: assemble.py BASE_CLONE FINAL_TREE OUT
BASE_CLONE stands at the base; a branch `series` is made in it. The final tree is one checkout with everything in."""
import hashlib, json, pathlib, re, shutil, subprocess, sys
B, T, O = map(lambda x: pathlib.Path(x).resolve(), sys.argv[1:4])
git = lambda *a: subprocess.run(["git", "-C", str(B), *a], check=True, capture_output=True, text=True).stdout
git("checkout", "-q", "-B", "series", "base0")
L = "reference/lean/E4-shelf"; X = "examples"
def copy(*paths):
    for p in paths:
        s, d = T / p, B / p
        if s.is_dir(): shutil.copytree(s, d, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__", ".lake"))
        else: d.parent.mkdir(parents=True, exist_ok=True); shutil.copy(s, d)
def imports(*names):
    f = B / L / "Shelf4.lean"; f.write_text(f.read_text() + "".join(f"import Shelf4.{n}\n" for n in names))
rows = {}
def shelf(*names):          # catalogue rows taken from the final one, then its digest in run.py
    final = {r["name"]: r for r in json.loads((T / X / "catalogue.json").read_text())}
    c = B / X / "catalogue.json"; have = {r["name"]: r for r in json.loads(c.read_text())}
    for n in names: have[n] = final[n]
    c.write_text(json.dumps([have[n] for n in sorted(have)], indent=2, ensure_ascii=False) + "\n")
    f = B / X / "run.py"; f.write_text(re.sub(r"CAT_SHA = '\w+'", f"CAT_SHA = '{hashlib.sha256(c.read_bytes()).hexdigest()}'", f.read_text()))
def readme(count, row=None):
    f = B / X / "README.md"; s = f.read_text()
    new = re.search(r"It runs .*? lines like these:", s); s = s.replace(new[0], count)
    if row:
        line = next(l for l in (T / X / "README.md").read_text().splitlines() if l.startswith(f"| [{row}]"))
        at = [l for l in s.splitlines() if l.startswith("| [1")][-1]; s = s.replace(at, at + "\n" + line)
    f.write_text(s)
def runpy(a, b):            # the hunk between two texts of the final run.py
    f = B / X / "run.py"; s = f.read_text(); assert s.count(a) == 1, a; f.write_text(s.replace(a, b))
(O / "series").mkdir(parents=True, exist_ok=True); (O / "owner").mkdir(exist_ok=True)
def done(folder, name, message):
    git("add", "-A"); assert not subprocess.run(["git", "-C", str(B), "diff", "--cached", "--check"], capture_output=True).returncode, name
    git("commit", "-q", "-m", message)
    (O / folder / f"{name}.patch").write_bytes(subprocess.run(["git", "-C", str(B), "diff", "--binary", "--full-index", "HEAD~1", "HEAD"], check=True, capture_output=True).stdout)
    (O / folder / f"{name}.msg").write_text(message + "\n"); rows[f"{folder}/{name}"] = (git("rev-parse", "HEAD^{tree}").strip(), git("rev-parse", f"HEAD:{L}").strip(), git("rev-parse", "HEAD:examples").strip())
R = L + "/Shelf4/Rows/"
copy(f"{L}/Shelf4/Proth", f"{L}/data/16-proth-prime.json"); imports("Proth.Cost")
done("series", "01-proofs-16", "Prove what program 16 says and what it costs\n\nA yes means that n is prime, for every input, allowance and schedule. Exactly the\nright certificates get it, and the price of every input is a formula.")
copy(*(R + f"{n}.lean" for n in "Math Program Read Fold Proof Frame Main Examples".split()), f"{L}/data/17-binary-equations.json"); imports("Rows.Examples")
done("series", "02-proofs-17", "Prove that both kinds of yes of program 17 are right\n\nOne says that the given digits solve the equations, the other that nothing does.")
copy(*(R + f"{n}.lean" for n in "Existence Converse Whole Plain".split())); imports("Rows.Plain")
done("series", "03-proofs-17-converse", "Prove that every right certificate of program 17 gets its yes\n\nAnd that equations without a solution always have such a certificate. Plain.lean says\nthe two words of the statements once more, with sums and remainders alone.")
copy(*(R + f"{n}.lean" for n in "ParityCost ParityBound TariffBound RowCost SatCost UnsatCost RowsSatBound UnsatBound MainSatCost MainUnsatCost Allowance".split())); imports("Rows.Allowance")
done("series", "04-proofs-17-price", "Prove the exact price of program 17 and an allowance that is always enough")
copy(f"{L}/Shelf4/Network", f"{L}/data/18-sorting-network.json"); imports("Network.Answered")
done("series", "05-proofs-18", "Prove that both answers of program 18 are right\n\nA yes: the network sorts every list. A no: here is a list that it doesn't sort. And\nevery network gets one of the two, if the allowance is large enough.")
copy(f"{L}/Shelf4/Count", f"{L}/data/19-primes-below.json"); imports("Count.Proved")
done("series", "06-proofs-19", "Prove that program 19 counts the primes below N")
final_run = (T / X / "run.py").read_text()
s = (B / X / "run.py").read_text(); bits = final_run[final_run.index("    if kind == 'bits':"):final_run.index("    raise ValueError('unknown example kind')")]
(B / X / "run.py").write_text(final_run.replace(bits, ""))
copy(f"{X}/10-pell-least-solution"); shelf("10-pell-least-solution/edition-4", "10-pell-least-solution/edition-3-faster")
readme("It runs 15 programs with two inputs each, one of them also in two other forms, and prints 34 lines like these:")
done("series", "07-second-form-of-10", "Put a form for edition 4 beside program 10, and a faster one for edition 3\n\nThe same question on the same page. run.py now takes a folder in a folder.")
for i, (name, title) in enumerate((("16-proth-prime", "Add program 16, one power that shows a number to be prime"),
        ("17-binary-equations", "Add program 17, equations in 0 and 1 with a solution or without\n\nWith a program for edition 3 by another author, to compare with."),
        ("18-sorting-network", "Add program 18, which says whether a sorting network sorts everything\n\nWith a program for edition 3 by another author, to compare with."),
        ("19-primes-below", "Add program 19, how many primes are below N\n\nWith a program for edition 3, to compare with."))):
    copy(f"{X}/{name}"); two = name.startswith("19")
    if name.startswith("17"): runpy("    raise ValueError('unknown example kind')", bits + "    raise ValueError('unknown example kind')")
    shelf(name, *([name + "/edition-3"] if two else []))
    readme(f"It runs {16 + i} programs with two inputs each, one of them also in two other forms, and prints {36 + 2 * i} lines like these:", name)
    if two: copy(f"{X}/README.md")
    done("series", f"{8 + i:02}-program-{name[:2]}", title)
copy(f"{L}/checks", f"{L}/README.md")
done("series", "12-check-and-readme", "Let one check cover the seven proved programs of edition 4\n\nThe audit writes every statement out with the words under it. The check compares the\nshelf's files byte for byte with those of the proofs, and plants 51 faults.")
diff = subprocess.run(["diff", "-r", "-x", ".git", "-x", ".lake", "-x", "__pycache__", str(B), str(T)], capture_output=True, text=True).stdout
assert not diff, diff[:2000]
git("branch", "-f", "series-end")
own = O.parent / "owner-src"
for name, files, message in (("a-page", None, "Add a page: what edition 4 is good for"), ("b-front-page", None, "Order the front page of the shelf by what a visitor wants to see"),
                             ("c-larger-grants", None, "Let run.py take grants up to 10^9, for a prime of 100 digits")):
    git("checkout", "-q", "-B", "own", "series-end"); shutil.copytree(own / name, B, dirs_exist_ok=True)
    done("owner", name, message)
git("checkout", "-q", "series-end")
(O / "trees.txt").write_text("patch, tree of the repository, tree of reference/lean/E4-shelf, tree of examples\n" + "".join(f"{k}  {' '.join(v)}\n" for k, v in rows.items()))
for d in ("series", "owner"):
    (O / d / "SHA256SUMS").write_text("".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n" for p in sorted((O / d).iterdir()) if p.suffix in (".patch", ".msg")))
print((O / "trees.txt").read_text())
