"""carry.py: for the proposed patch 2. Wrong texts of a driver, which the check of the image must refuse, and the runtime test of a missing carry (mingw -O0)."""
import json, re, subprocess, tempfile
from pathlib import Path
import gen, rig
import a1_bundle, check_image as CI

data = rig.raw(gen.make(8)); made = rig.units(data); text = made["program.c"].decode()
line = "a1_carry(r,call,given,pass);\n"
assert line in text
first = re.search(r"if\(call==\d+\) \{ if\(!definition_\d+\(r,caller,\d+,pass\)\) return false; \}", text)[0]
WRONG = {"the right text": text, "no carry": text.replace(line, "(void)given;\n", 1), "the carry twice": text.replace(line, line * 2, 1), "a carry in each turn": text.replace(line + "do {\n", "do {\n" + line, 1),
         "a carry after the first way": text.replace(line, "", 1).replace(first, first.replace("return false; }", "return false; " + line.strip() + " }"), 1)}
for name, t in WRONG.items():
    with tempfile.TemporaryDirectory(dir=rig.WORK) as d:
        for n, b in made.items():
            if n.endswith(".h"):
                Path(d, n).write_bytes(b)
        Path(d, "program.c").write_text(t)
        subprocess.run(["x86_64-w64-mingw32-gcc", "-std=c11", "-O0", "-fno-inline", "-S", "program.c"], cwd=d, check=True, capture_output=True)
        s = Path(d, "program.s").read_text()
    said = "TAKEN"
    for f, planned in a1_bundle.call_sites(data).items():
        lines = [x.strip() for x in s.split("\n" + f + ":\n", 1)[1].splitlines()]
        try:
            CI.checked_sites(f, CI.Body(lines[:lines.index(".seh_endproc")], dict(symbol=f)), planned)
        except CI.GateError as e:
            said = e.record["check"]
    print(json.dumps({name: said}))
