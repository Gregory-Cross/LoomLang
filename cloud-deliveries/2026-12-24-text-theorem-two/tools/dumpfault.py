import sys; from panel2 import *
s=real["whole"]; OUT.mkdir(exist_ok=True); good=expected(text(s)); c=dumped("f",s); print("tables equal:",c==good)
t=text(s); r=[l for l in t.split("\n") if l.startswith('{"c","main.c"')][0]; x=r.split(","); x[17],x[18]=x[18],x[17]
print("with choice and alternative exchanged in what is expected:",c==expected(t.replace(r,",".join(x)))); print(c.splitlines()[-1])
