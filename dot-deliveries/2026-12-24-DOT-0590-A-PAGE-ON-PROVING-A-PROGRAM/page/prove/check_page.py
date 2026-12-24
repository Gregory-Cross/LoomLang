"""Execute the actual shell blocks in PROVE.md in order.
Run from anywhere in an installed source tree with the E3 Linux evaluator built
as in RUN.md. This check never emails, installs, or accesses the network.
"""
from pathlib import Path
import hashlib, os, re, subprocess
HERE=Path(__file__).resolve().parent
PAGE=HERE.parent/"PROVE.md"
ROOT=HERE.parents[2]
old=hashlib.sha256((HERE/"SquareGenerated.lean").read_bytes()).hexdigest()
blocks=re.findall(r"(?m)^\x60\x60\x60sh\n(.*?)^\x60\x60\x60\s*$", PAGE.read_text(),flags=re.S)
if len(blocks)!=4:raise SystemExit("Expected four page command blocks")
cmd="set -eu\n"+"\n".join(blocks)
proc=subprocess.run(["sh","-c",cmd],cwd=ROOT,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=180)
print(proc.stdout, end="")
if proc.returncode:raise SystemExit(proc.returncode)
now=hashlib.sha256((HERE/"SquareGenerated.lean").read_bytes()).hexdigest()
if old!=now:raise SystemExit("Generated Lean file changed")
need=["Result: 16","638 work and 50 construction.","Proof tool ready.",
      "Same program: 1 definition.","Square.everyReturn","Square.squareReturnsNat","Square.enough",
      "Square.exactPrice","{ W := 28, C := 2 }","{ W := 158, C := 9 }",
      "{ W := 638, C := 50 }","{ W := 1191, C := 106 }"]
for x in need:
    if x not in proc.stdout:raise SystemExit("Missing expected page output: "+x)
if "sorryAx" in proc.stdout or "error:" in proc.stdout:raise SystemExit("Unaccepted proof")
print("PROVE page blocks: passed")
