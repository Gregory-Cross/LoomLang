#!/usr/bin/env python3
"""Plants faults in copies of this folder; the proof named beside each must then fail.

Run it in the folder that has LoomE3Integers.lean, with `lake` on the path. The unchanged copy is
built first and must pass. Exit 1 if a fault goes unnoticed or a different proof fails first."""
import re, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
FAULTS = [
    ("the step from Q to Q+1 is dropped", "Division", "fundedNegative_right",
     "(signed (!y.isNegative) (x.magnitude / y.magnitude + 1),",
     "(signed (!y.isNegative) (x.magnitude / y.magnitude),"),
    ("the pair (0,x) for y = 0 is said to have r >= 0 for every x", "ByZero", "zeroPair_nonneg_iff",
     "0 ≤ (zeroPair x).2.value ↔ x.isNegative = false", "0 ≤ (zeroPair x).2.value ↔ True"),
    ("the schedule emits the digits of Q in place of Q+1", "Schedule", "emitFundedNegative_right",
     "⟨(plusOne st.lowest st.quotient).take", "⟨st.quotient.take"),
    ("the place t is not noted in a round with digit 0", "Schedule", "round_inv",
     "lowest := if y then st.lowest else k", "lowest := st.lowest"),
    ("a round with relation \"equal\" does not subtract", "Schedule", "round_inv",
     "let y := compareDown shifted d' != .lt", "let y := compareDown shifted d' == .gt"),
    ("R = a+4 for funded-negative", "Widths", "pairCells_le",
     "| .fundedNegative => a + 5", "| .fundedNegative => a + 4"),
]


def build(folder, module):
    run = subprocess.run(["lake", "-f", "lakefile-integers.toml", "build", module], cwd=folder,
                         capture_output=True, text=True, encoding="utf-8")
    return run.returncode, run.stdout + run.stderr


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    bad = 0
    with tempfile.TemporaryDirectory() as temp:
        base = Path(temp) / "E3"
        shutil.copytree(HERE, base)
        code, out = build(base, "LoomE3Integers")
        print(f"control, nothing changed: {'builds' if code == 0 else 'FAILS'}")
        if code:
            print(out)
            return 1
        for number, (what, file, theorem, old, new) in enumerate(FAULTS, 1):
            path = base / "LoomE3" / "Integers" / f"{file}.lean"
            text = path.read_bytes()
            if text.count(old.encode()) != 1:
                print(f"{number}. {what}: the place of the fault was not found once")
                bad += 1
                continue
            changed = text.replace(old.encode(), new.encode())
            path.write_bytes(changed)
            code, out = build(base, f"LoomE3.Integers.{file}")
            path.write_bytes(text)
            errors = re.findall(rf"^error: LoomE3[/\\]Integers[/\\]{file}\.lean:(\d+):\d+: (.*)", out, re.M)
            where = None
            if errors:
                lines = changed.decode("utf-8").splitlines()[:int(errors[0][0])]
                heads = [m.group(1) for m in (re.match(r"(?:private )?theorem (\S+)", s) for s in lines) if m]
                where = heads[-1] if heads else None
            good = code != 0 and where == theorem
            bad += not good
            print(f"{number}. {what} ({file}.lean): "
                  + (f"noticed, first in {where}, line {errors[0][0]}: {errors[0][1]}" if errors else "NOT NOTICED")
                  + ("" if good else f"  UNEXPECTED, {theorem} was named"))
    print(f"faults: {len(FAULTS)}, unnoticed or elsewhere: {bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
