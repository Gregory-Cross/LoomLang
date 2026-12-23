"""Compile a4_nat.c, driver.c and the runtime's own m1_nat.c and a1_nat.c, and run the program on a corpus."""
from pathlib import Path
import os
import subprocess

HERE = Path(__file__).resolve().parent
NEW = HERE.parent / "runtime"
RUNTIME = HERE.parents[2] / "compiler/m2/runtime"
WARN = ["-std=c11", "-Wall", "-Wextra", "-Wpedantic", "-Werror"]
WATCH = "-DA4_WATCH"
ADDRESS = ["gcc", "-O1", "-g", WATCH, "-fsanitize=address,undefined", "-fno-sanitize-recover=all"]
# (name, digits of a size_t, compiler and flags, only the prices?)
VARIANTS = (
    ("gcc -O1, address and undefined", 64, ADDRESS, False),
    ("clang -O1, undefined (trap)", 64, ["clang", "-O1", WATCH, "-fsanitize=undefined", "-fsanitize-trap=all"], False),
    ("gcc -O3, no hook", 64, ["gcc", "-O3"], False),
    ("clang -O3, no hook", 64, ["clang", "-O3"], False),
    ("gcc -m32 -O2", 32, ["gcc", "-m32", "-O2", WATCH], False),
    ("clang, any wrap in a price traps", 64, ["clang", "-O1", "-fsanitize=undefined,unsigned-integer-overflow", "-fsanitize-trap=all"], True),
    ("clang -m32, any wrap in a price traps", 32, ["clang", "-m32", "-O1", "-fsanitize=undefined,unsigned-integer-overflow", "-fsanitize-trap=all"], True),
)


def objects(folder, command):
    """Everything but a4_nat.c. The runtime's own files are compiled as they are, without -Werror."""
    folder.mkdir(parents=True, exist_ok=True)
    out = []
    for source, warn in ((HERE / "driver.c", WARN), (RUNTIME / "a1_nat.c", ["-std=c11"]), (RUNTIME / "m1_nat.c", ["-std=c11"])):
        out.append(folder / (source.stem + ".o"))
        subprocess.run([*command, *warn, "-I", RUNTIME, "-I", NEW, "-c", source, "-o", out[-1]], check=True)
    return out


def program(folder, command, others, text=None):
    """text: another a4_nat.c, for a plant. A plant may leave a name unused."""
    folder.mkdir(parents=True, exist_ok=True)
    source, warn = NEW / "a4_nat.c", WARN
    if text is not None:
        source, warn = folder / "a4_nat.c", ["-std=c11", "-w"]
        source.write_text(text)
    subprocess.run([*command, *warn, "-I", RUNTIME, "-I", NEW, source, *others, "-o", folder / "driver"], check=True)
    return folder / "driver"


def ask(driver, lines, patience=100):
    """(lines out, None or how it ended)."""
    env = dict(os.environ, ASAN_OPTIONS="hard_rss_limit_mb=1000:allocator_may_return_null=1")
    try:
        p = subprocess.run([driver], input="\n".join(lines) + "\n", capture_output=True, text=True, timeout=patience, env=env)
    except subprocess.TimeoutExpired as e:
        return (e.stdout or b"").decode().split("\n")[:-1], "no end after %d seconds" % patience
    said = [s for s in p.stderr.split("\n") if "ERROR" in s or "runtime error" in s]
    end = "exit %d" % p.returncode
    if said:
        end = "address checker" if "AddressSanitizer" in said[0] else "undefined behaviour checker"
    return p.stdout.split("\n")[:-1], end if p.returncode else None
