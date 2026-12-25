"""python3 docs/start/prove/check_page.py: does ../PROVE.md still say what happens?

Runs the commands of the page in its order, in the folder of the repository, with the evaluator that RUN.md builds in ../loom-linux. Then:
  every block `text` must come out of the commands above it, every block `lean` must stand in a proof file;
  every name in `code` must be one of the files here or of ../../../reference/lean, and every link must lead to a file;
  the three mistakes must be refused with the words quoted, and pass once they are mended as written;
  SquareGenerated.lean must stay as it is, evens.json must give n(n+1), and no proof may be missing.
../PROVED.md: its commands, its Lean lines and its links too, and a program that adds 3 must be refused."""
import re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
bad = []


def check(ok, what, got=""):
    if not ok: bad.append(what + (f"\n    came out: {got[-600:]}" if got else ""))


def shell(lines, at):
    p = subprocess.run(["bash", "-c", f"set -e\n{lines}\npwd > '{HERE}/.check/place'\nexport -p | grep LEAN_PATH > '{HERE}/.check/path' || true"],
                       cwd=at, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8")
    check(p.returncode == 0, f"the command fails: {lines.strip()}", p.stdout)
    return p.stdout


def main():
    (HERE / ".check").mkdir(exist_ok=True); (HERE / ".check/path").write_text("")
    page = (HERE.parent / "PROVE.md").read_text(encoding="utf-8"); mistakes = (HERE / "MISTAKES.md").read_text(encoding="utf-8")
    proofs = "".join(f.read_text(encoding="utf-8") for f in (HERE / "SquareProof.lean", HERE / "SquarePrice.lean", HERE / "solutions/EuclidProof.lean", HERE / "AgainProof.lean"))
    before = (HERE / "SquareGenerated.lean").read_bytes()
    at, out, kinds, everything = ROOT, "", [], ""
    for kind, block in re.findall(r"^```(\w*)\n(.*?)^```$", page, re.S | re.M):
        kinds.append(kind)
        if kind == "sh":
            out = shell((HERE / ".check/path").read_text() + block, at); at = Path((HERE / ".check/place").read_text().strip()); everything += out
        elif kind == "text": check(block in out, f"the page prints this, the command doesn't: {block.strip()}", out)
        else: check(kind == "lean" and block in proofs, f"no such lines in a proof file: {block.strip()}")
    check(min(kinds.count(k) for k in ("sh", "text", "lean")) >= 3, "the page has lost its blocks")
    check("sorryAx" not in everything and "error" not in everything, "a proof is missing", everything)
    check((HERE / "SquareGenerated.lean").read_bytes() == before, "SquareGenerated.lean isn't what generate.py writes from square.json")
    setup = (HERE / ".check/path").read_text()      # what the page exported
    # after a change of names: another number, or a wrong place, must not pass
    proof, program = (HERE / "AgainProof.lean").read_text(encoding="utf-8"), (HERE / "AgainGenerated.lean").read_text(encoding="utf-8"); (HERE / ".check/again").mkdir(exist_ok=True)
    for what, a, b in (("a wrong place", proof.replace("fun _ => 1", "fun _ => 0"), program), ("another number", proof, program.replace("(.nat 1)", "(.nat 2)"))):
        check((a, b) != (proof, program), f"AgainProof.lean: nothing to change for {what}"); (HERE / ".check/again/AgainGenerated.lean").write_text(b, encoding="utf-8"); (HERE / ".check/again/Wrong.lean").write_text(a, encoding="utf-8")
        p = subprocess.run(["bash", "-c", setup + "cd .check/again && lean -o AgainGenerated.olean AgainGenerated.lean && LEAN_PATH=$PWD:$LEAN_PATH lean Wrong.lean"], cwd=HERE, capture_output=True, text=True, encoding="utf-8")
        check(p.returncode and "unsolved goals" in p.stdout, f"AgainProof.lean passes with {what}", p.stdout)
    p = subprocess.run(["bash", "-c", setup + "LEAN_PATH=$PWD/.check/again:$LEAN_PATH lean .check/Compare.lean"], cwd=HERE, capture_output=True, text=True, encoding="utf-8")   # the one with another number is still there
    check(p.returncode and "another one than that of the file" in p.stdout, "prepare.py lets another program pass", p.stdout)
    # your turn
    check("evens.lean is ready" in shell("python3 prepare.py evens", HERE).replace("EvensGenerated", "evens"), "evens.json isn't ready for a proof")
    check("Result: 20\n" in shell("python3 reference/ocaml/linux-quickstart.py ../loom-linux run docs/start/prove/evens.json", ROOT), "evens.json with input 4 doesn't give 4·5")
    # the exercise
    check("Same program: 2 definition(s)." in shell("python3 prepare.py euclid", HERE), "euclid.json isn't ready for a proof")
    out = shell(setup + "lean solutions/EuclidProof.lean", HERE); check("'Euclid.everyReturn' depends on axioms: [propext, Classical.choice, Quot.sound]" in out and "sorry" not in out and "error" not in out, "the solution of the exercise isn't accepted", out)
    check("Result: 3\n" in shell("python3 reference/ocaml/linux-quickstart.py ../loom-linux run docs/start/prove/euclid.json", ROOT), "euclid.json with 15 and 6 doesn't give 3")
    a, b, went = 15, 6, []
    while a != b: a, b = (a, b - a) if a < b else (a - b, b); went.append(f"({a}, {b})")
    check(f"{', '.join(went[:-1])} and {went[-1]}, and gives {a}" in page, "the way from 15 and 6 is another one", str(went))
    # names and links
    known = "\n".join(re.sub(r"/-.*?-/|--[^\n]*", "", f.read_text(encoding="utf-8"), flags=re.S) for d in (HERE, ROOT / "reference/lean/E3/LoomE3", ROOT / "reference/lean/E3-shelf/Shelf")
                      for f in d.rglob("*") if f.suffix in (".lean", ".json") or f.name == "prepare.py")
    for name, text in (("PROVE.md", page), ("MISTAKES.md", mistakes)):
        prose = re.sub(r"^```.*?^```$", "", text, flags=re.S | re.M)
        for code in re.findall(r"`([^`]+)`", prose):
            if "/" in code: continue                        # a command or a path
            for word in re.findall(r"[A-Za-z_][\w]*", code):
                if word not in ("NAME", "Name", "NameGenerated", "NameProof", "f_value", "body_f", "LoomLang", "sorryAx", "docs", "start", "prove", "check_page", "strongRecOn", "elan"):
                    check(re.search(rf"\b{word}\b", known), f"{name}: {word} is in no file")
        for link in re.findall(r"\]\((?!https?:)([^)#]+)", text):
            check(((HERE.parent if name == "PROVE.md" else HERE) / link).exists(), f"{name}: no file {link}")
    # the mistakes
    rows = re.findall(r"^\d\. \[(\d\d\.lean)\].*?: \"(.*?)\"\..*For `(.*?)` write `(.*?)`", mistakes, re.M)
    check(len(rows) == len(list((HERE / "mistakes").glob("*.lean"))) == 3, "MISTAKES.md and the folder mistakes don't fit")
    for file, says, old, new in rows:
        text = (HERE / "mistakes" / file).read_text(encoding="utf-8")
        run = lambda f: subprocess.run(["bash", "-c", f"{setup}lean {f}"], cwd=HERE, capture_output=True, text=True, encoding="utf-8")
        p = run(f"mistakes/{file}"); check(p.returncode and says in p.stdout, f"{file} isn't refused with: {says}", p.stdout)
        head, _, tail = text.rpartition(old); check(bool(head), f"{file} hasn't got: {old}")
        (HERE / ".check/mended.lean").write_text(head + new + tail, encoding="utf-8")
        p = run(".check/mended.lean"); check(not p.returncode, f"{file} is wrong also when mended", p.stdout)
    # the page for whoever knows no Lean
    page = (HERE.parent / "PROVED.md").read_text(encoding="utf-8"); shelf = ROOT / "reference/lean/E3-shelf"; first = (shelf / "Shelf/First.lean").read_text(encoding="utf-8")
    blocks = re.findall(r"^```(\w*)\n(.*?)^```$", page, re.S | re.M)
    check([k for k, _ in blocks] == ["lean"] * 4 + ["sh", "text"], "PROVED.md has other blocks")
    for kind, block in blocks:
        if kind == "sh": out = shell(block, ROOT)
        else: check(block in (first if kind == "lean" else out), f"PROVED.md, this isn't so: {block.strip()}", out if kind == "text" else "")
    for link in re.findall(r"\]\((?!https?:)([^)#]+)", page): check((HERE.parent / link).exists(), f"PROVED.md: no file {link}")
    head, two, tail = first.partition('(.lit (at_ "right") (.nat 2))'); check(bool(two), "First.lean: no 2 to exchange")
    (HERE / ".check/three.lean").write_text(head + two.replace("2", "3") + tail, encoding="utf-8")
    p = subprocess.run(["lake", "env", "lean", str(HERE / ".check/three.lean")], cwd=shelf, capture_output=True, text=True, encoding="utf-8")
    check(p.returncode and "error" in p.stdout, "a program that adds 3 isn't refused", p.stdout)
    print("\n".join(bad)); print(f"PROVE.md and PROVED.md: {'as they say' if not bad else f'{len(bad)} things are not as they say'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); sys.exit(main())
