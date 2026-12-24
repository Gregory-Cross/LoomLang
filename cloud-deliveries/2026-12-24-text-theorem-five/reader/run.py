"""Builds the image of a text and runs starts. Same program, other input, grant or schedule. All ends compared: exit, standard output, message."""
import os,json,sys,copy
from pathlib import Path
H=Path(__file__).resolve().parent; S=H.parent
os.environ.update(LOOM_TREE=str(S/"e3"),LOOM_WORK=str(H/"work"),LOOM_TEXTS=str(S/"cloud-deliveries")); sys.path.insert(0,str(H))
import base
T=S/"e3/reference/lean/E3-text/texts"
B=base.Bench(base.TREE,H/"work/images")
def doc(name): return json.loads((T/(name+".json")).read_text())
def text(name): return (T/(name+".c.txt")).read_text()
def image(name,t): return B.image(doc(name),lambda u:u[:u.index('#include "a1.h"')]+t,single=False)
def stop(d,o,v,after="hold"): return dict(selection=[d,o,int(v)],after=after,cause="stack guard")
def start(name,input=None,w=None,c=None,schedule=None,edit=None):
    d=doc(name)
    if input is not None: # an entry that has this value already gets the handle, since no two entries may hold one value
        (h,k),=d["admissions"].items(); there=[l for l,v in d["pool"].items() if l!=k and v==input and type(v) is int]
        if there: d["admissions"][h]=there[0]; del d["pool"][k]
        else: d["pool"][k]=input
    if w is not None: d["grant"]["W"]=w
    if c is not None: d["grant"]["C"]=c
    if schedule: d["context"]["schedule"]=schedule
    if edit: edit(d)
    return d
def go(p,d):
    e,o,m,live,_=B.run(p,d); return e,o,m
