"""What the kernel says of compiled files, for fingerprints.py and build.py: `judged`.

Export.lean writes the declarations of the files, and of all of ours under them, as text; Judge.lean builds them anew from it and gives each to Lean's kernel. The
second program sees no compiled file but Lean's own, runs in an empty folder and gets none of the variables of the first. Nothing of the files' code runs in either."""
import functools, os, subprocess, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


class Refused(Exception):
    pass


def quiet():
    """The variables of this process without those that tell Lean and lake where to look."""
    return {**{k: v for k, v in os.environ.items() if not k.upper().startswith(("LEAN", "LAKE", "ELAN_TOOLCHAIN"))}, "LEAN_NUM_THREADS": "1"}


@functools.cache
def lean_folder():
    """Where the Lean is that ../lean-toolchain names. Asked in this folder, where no lakefile of another has a say."""
    return Path(subprocess.run(["lean", "--print-prefix"], cwd=HERE, env=quiet(), stdout=subprocess.PIPE, check=True, text=True, encoding="utf-8").stdout.strip())


def judged(modules, names, place, more=None):
    """The answer of Judge.lean, line by line, and the number of files. `more` are the variables with which compiled files are found, by default those of `lake env`."""
    lean = [str(lean_folder() / "bin/lean"), "-s65536"]
    with tempfile.TemporaryDirectory() as tmp:
        text, out = Path(tmp) / "text", Path(tmp) / "out"
        with open(text, "wb") as f:
            f.write("".join(f"W {n}\n" for n in names).encode("utf-8"))
            f.flush()
            p = subprocess.run([*([] if more else ["lake", "env"]), *lean, "--run", str(HERE / "Export.lean"), *modules], cwd=place, env={**quiet(), **(more or {})}, stdout=f, stderr=subprocess.PIPE)
        if p.returncode:
            raise Refused(p.stderr.decode("utf-8", "replace").strip()[-1500:] or "Export.lean ended without a word")
        p = subprocess.run([*lean, str(HERE / "Judge.lean")], cwd=tmp, env={**quiet(), "JUDGE_TEXT": str(text), "JUDGE_OUT": str(out)}, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        if p.returncode or not out.exists():
            raise Refused(p.stdout.decode("utf-8", "replace").strip()[-1500:] or "Judge.lean ended without a word")
        with open(text, "rb") as f:
            files = sum(line.startswith(b"F ") for line in f)
        return out.read_text(encoding="utf-8").split("\n")[:-1], files
