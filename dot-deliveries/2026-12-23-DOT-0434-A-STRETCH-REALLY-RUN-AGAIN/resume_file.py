from restart import *
import sys,pathlib
d=parse(pathlib.Path(sys.argv[1]).read_bytes());m=Machine.restore(d,sys.argv[2],pathlib.Path(sys.argv[3]).read_bytes())
while not m.done:
 m.step();sys.stdout.buffer.write(m.pop_output())
sys.stdout.flush()
sys.stderr.write(hashlib.sha256(m.snapshot()).hexdigest()+'\n')
