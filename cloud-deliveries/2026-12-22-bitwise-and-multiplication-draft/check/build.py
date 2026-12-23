"""Build the driver with the runtime's own m1_nat.c and a1_nat.c. `build(folder, compiler, flags, edits)` gives the program's path."""
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parents[2] / "compiler/m2/runtime"
NEW = HERE.parent / "runtime"
WARN = ["-std=c11", "-Wall", "-Wextra", "-Wpedantic", "-Werror"]
SANITIZE = ["-O1", "-g", "-DA4_WATCH", "-fsanitize=address,undefined", "-fno-sanitize-recover=all"]


def build(folder, compiler="gcc", flags=SANITIZE, edits=(), driver="driver.c", name="driver"):
    """edits: (old, new) pairs for a4_nat.c. Each old text must be there exactly once."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    text = (NEW / "a4_nat.c").read_text()
    for old, new in edits:
        assert text.count(old) == 1, (text.count(old), old)
        text = text.replace(old, new)
    (folder / "a4_nat.c").write_text(text)
    program = folder / name
    # The runtime's own files keep their warnings to themselves: only the new file and the driver are held to -Werror.
    for source, warn in ((folder / "a4_nat.c", WARN), (HERE / driver, WARN), (RUNTIME / "a1_nat.c", ["-std=c11"]), (RUNTIME / "m1_nat.c", ["-std=c11"])):
        subprocess.run([compiler, *warn, *flags, "-I", RUNTIME, "-I", NEW, "-c", source, "-o", folder / (source.stem + ".o")], check=True)
    subprocess.run([compiler, *flags, *(folder / (s + ".o") for s in ("a4_nat", Path(driver).stem, "a1_nat", "m1_nat")), "-o", program], check=True)
    return program
