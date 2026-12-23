#!/usr/bin/python3
import sys,pathlib
P=pathlib.Path(__file__).resolve().parent
M=next((P.parent/'inputs/dot-deliveries').glob('*0406*'))
sys.path.insert(0,str(M))
import corrected
if len(sys.argv)!=5 or sys.argv[3]!='program-stdin':sys.exit(2)
raw=sys.stdin.buffer.read()
if len(raw)!=int(sys.argv[4]):sys.exit(2)
rc,b=corrected.evaluate(raw,sys.argv[2]);sys.stdout.buffer.write(b)
if rc==2:sys.stderr.write("independent model refuses document; exact diagnostic unknown\n")
sys.exit(rc)
