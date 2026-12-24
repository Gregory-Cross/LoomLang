"""The evaluator's limit on the width of a number that a4-pair forms (8,000,000 digits, E4-e), tried with a small one.
python -B a4_limit.py BUILD NEW_FOLDER       hold the build and run slots; about ten seconds, nothing in the repository is written

BUILD is the folder of an evaluator's build with its staged sources (reference/ocaml/run.py build --out, or linux-quickstart.py). They are copied, the one line
`let digits_bound = 8_000_000` becomes 8, and the copy is linked again, by the compiler and with the environment that BUILD/build.json names. Without that file (Linux) it is ocamlopt. No start can reach the real limit in reasonable time: the remainder of a division above it
needs a document of millions of digits and hours. Everything but that number is the evaluator's own text. The real limit isn't touched, and BUILD isn't written.
The twins leave out one of the two checks of a division. Each must be noticed."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

MODULES = "nat json json_in probe_switch core resolved_graph arithmetic program admission driver".split()
LINE, SMALL = "let digits_bound = 8_000_000", "let digits_bound = 8"
TWINS = {"the quotient isn't checked": "ignore (Bits.grown ~site ~visit (Nat.of_int qw));", "the remainder isn't checked": "ignore (Bits.grown ~site ~visit (Nat.of_int rw))",
         "a short division isn't checked": "ignore (Bits.grown ~site ~visit (Nat.of_int x))"}
# what: the operation, left, right, an allowance or a stop, and the width that the limit names, or None if the run ends by itself
CASES = [
    ("a remainder of 8 digits", "divmod", 256 + 255, 256, {}, None), ("a remainder of 9 digits", "divmod", 512 + 256, 512, {}, 9),
    ("a quotient of 8 digits", "divmod", 255 * 2 + 1, 2, {}, None), ("a quotient of 9 digits", "divmod", 256 * 2 + 1, 2, {}, 9), ("both of 9 digits: the quotient is named", "divmod", (1 << 9) * (1 << 9) + 511, 1 << 9, {}, 10),
    ("a short division of 8 digits", "divmod", 255, 256, {}, None), ("a short division of 9 digits", "divmod", 256, 512, {}, 9), ("a division by zero forms no number", "divmod", 1 << 20, 0, {}, None),
    ("a product of 8 digits", "mul", 15, 17, {}, None), ("a product of 9 digits", "mul", 16, 16, {}, 9), ("a sum of 9 digits", "add", 255, 1, {}, 9), ("a difference of 9 digits", "sub", 257, 1, {}, 9),
    ("a left shift to 9 digits", "shl", 1, 8, {}, 9), ("a right shift to 9 digits", "shr", 512, 1, {}, 9), ("`and` of 9 digits", "and", 511, 256, {}, 9), ("`or` of 9 digits", "or", 256, 1, {}, 9), ("`xor` of 9 digits", "xor", 256, 1, {}, 9),
    ("`xor` of long numbers to a short one", "xor", 1 << 20, (1 << 20) + 1, {}, None), ("a refusal for work comes before the limit", "divmod", 768, 512, dict(W=9), None), ("a refusal for construction comes before it", "divmod", 768, 512, dict(C=12), None),
    ("a stop before the quote comes before it", "divmod", 768, 512, dict(after="before-quote"), None), ("a stop at hold comes before it", "divmod", 768, 512, dict(after="hold"), None), ("a stop at commit comes after it", "divmod", 768, 512, dict(after="commit"), 9)]


def start(op, x, y, more):
    pool = {"x": x, "y": y} if x != y else {"x": x}
    after = more.get("after")
    return dict(batch="L", start="s", context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile="a4-pair"), export="b", program="P",
                schedule=dict(selection=["d", "n", 1], after=after, cause="c") if after else "no-external-interruption", scope="serial-root"), pool=pool, admissions=dict(h="x"), offered=["h"], builtin_pool=[],
                grant=dict(W=more.get("W", 10 ** 6), C=more.get("C", 100)), declarations=[], selection=["d", "n", 1],
                program=dict(entry="d", definitions=dict(d=dict(parameters=["p"], root="n", sites=dict(n=["prim", op, ["a", "b"]], a=["local", "d.p"], b=["literal", "y" if x != y else "x"])))))


def compiler_of(build):
    """The compiler and its environment. run.py builds with neither from the shell, so a shell on Windows need not have them."""
    if not (build / "build.json").exists():
        return "ocamlopt", dict(os.environ)
    kept = json.loads((build / "build.json").read_text(encoding="utf-8"))
    return str(Path(kept["toolchain_root"]) / "ocaml/bin/ocamlopt.opt.exe"), kept["environment"]


def linked(build, folder, compiler, gone=None):
    """The evaluator with the small limit, and without the text `gone`."""
    folder.mkdir(parents=True)
    command, env = compiler
    env = dict(env, TEMP=str(folder.resolve()), TMP=str(folder.resolve()))
    for file in build.iterdir():
        if file.suffix in (".ml", ".mli"):
            shutil.copy(file, folder)
    program = folder / "program.ml"
    text = program.read_bytes().decode("utf-8")
    for old, new in [(LINE, SMALL)] + ([(gone, "()" if gone.endswith(")") else "")] if gone else []):
        if text.count(old) != 1:
            raise SystemExit("program.ml has %d times: %s" % (text.count(old), old))
        text = text.replace(old, new)
    program.write_bytes(text.encode("utf-8"))
    compat = (folder / "compat.ml").exists()       # linux-quickstart.py puts it before the modules, for an older compiler
    if compat:
        subprocess.run([command, "-w", "-a", "-c", "compat.ml"], cwd=folder, env=env, check=True)
    for name in MODULES:
        for suffix in (".mli", ".ml"):
            if (folder / (name + suffix)).exists():
                subprocess.run([command, "-w", "-a", *(["-open", "Compat"] if compat else []), "-c", name + suffix], cwd=folder, env=env, check=True)
    subprocess.run([command, "-o", "limited.exe", *(["compat.cmx"] if compat else []), *(n + ".cmx" for n in MODULES)], cwd=folder, env=env, check=True)
    return folder / "limited.exe"


def wrong(evaluator, real):
    """The cases that end otherwise than they must."""
    out = []
    for what, op, x, y, more, width in CASES:
        wire = (json.dumps(start(op, x, y, more), separators=(",", ":")) + "\n").encode()
        got, whole = (subprocess.run([str(e), "L/s", "ordinary", "program-stdin", str(len(wire))], input=wire, capture_output=True, timeout=60) for e in (evaluator, real))
        if whole.returncode:
            raise SystemExit("%s: the real evaluator ends with exit %d" % (what, whole.returncode))
        if width is None:
            right = (got.returncode, got.stdout) == (0, whole.stdout)
        else:       # the lines before the event, the site, the visit and the width, and an exit that is no refusal
            words = "the result at d.n, visit 1, has %d binary digits, and it forms at most 8" % width
            lines = whole.stdout.splitlines(True)
            right = got.returncode == 4 and words in got.stderr.decode() and got.stdout == b"".join(lines[:3])
        if not right:
            out.append(what)
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("build", type=Path)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    args.folder.mkdir()
    real = next(p for p in (args.build / "evaluator.exe", args.build / "evaluator") if p.exists()).resolve()
    compiler = compiler_of(args.build)
    failed = wrong(linked(args.build, args.folder / "small", compiler), real)
    unseen = [what for k, (what, text) in enumerate(TWINS.items()) if not wrong(linked(args.build, args.folder / ("twin%d" % k), compiler, text), real)]
    print(json.dumps(dict(cases=len(CASES), failed=failed, twins=len(TWINS), unseen=unseen)))
    return 1 if failed or unseen else 0


if __name__ == "__main__":
    sys.exit(main())
