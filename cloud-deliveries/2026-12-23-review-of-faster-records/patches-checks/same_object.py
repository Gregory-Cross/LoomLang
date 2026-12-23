"""RECOMMENDED.patch is runs-macro with one comment more: the same machine code? python3 -B same_object.py NEW_FOLDER"""
import subprocess, sys
from pathlib import Path
H = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(H / "shared")]; import build as B
T = {"runs-macro": B.arms()["runs-macro"], "recommended": B.patched(H / "RECOMMENDED.patch"), "macro": B.arms()["macro"]}
for g, inc in (("gcc", B.HERE / "include"), ("x86_64-w64-mingw32-gcc", None)):
    s = B.Shop(Path(sys.argv[1]) / g, g, include=inc)
    for ed, f in dict(E1="E1/mixed/MIX3.json", E2="E2/mixed/PGLEN.json", E3="E3/mixed/G28.json").items():
        for mode in ("production", "development"):
            code = {n: subprocess.run(["objdump", "-dr", "--no-show-raw-insn", str(s.object(s.units((B.M2 / "editions" / f).read_bytes(), t, mode), "m1_records.c"))], capture_output=True, text=True).stdout.split("Disassembly", 1)[1] for n, t in T.items()}
            print(g, ed, mode, "recommended = runs-macro:", code["recommended"] == code["runs-macro"], "| = macro (must be False):", code["recommended"] == code["macro"])
