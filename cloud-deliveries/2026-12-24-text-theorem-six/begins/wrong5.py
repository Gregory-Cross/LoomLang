import json,sys
from pathlib import Path
import lab
T=lab.S/"e4/reference/lean/E4-text/texts"; O=Path(sys.argv[1])
d=json.loads((T/"sum.json").read_bytes()); e=json.loads(json.dumps(d)); print("literals",{k:v for k,v in d["pool"].items()})
e["pool"]["one"]=2
t=lab.a1_emit.emit(lab.raw(e),"production"); t=t[0] if isinstance(t,tuple) else t; t=t if isinstance(t,bytes) else t.encode()
(O/"wrong-5.c.txt").write_bytes(t); (O/"other.json").write_bytes(lab.raw(e))
a=(T/"sum.c.txt").read_text().splitlines(); b=t.decode().splitlines(); print("lines that differ",sum(x!=y for x,y in zip(a,b)),len(a)==len(b))
(O/"l5").write_text(f"{T}/sum.json {T}/sum.c.txt\n{T}/sum.json {O}/wrong-5.c.txt\n{O}/other.json {O}/wrong-5.c.txt\n{O}/other.json {T}/sum.c.txt\n")
f=lab.image(e,harness=False); z=lab.run(f,d); print("the wrong image on sum's start: exit",z.exit,"bytes",len(z.out),z.err)
