"""usage: lead67.py AUTHOR_FOLDER_0367 (unpacked with tools/restore.py) THIS_FOLDER"""
import json,sys; from e3 import *
A,R=sys.argv[1:3]
P,_,_,_=from_doc(json.load(open(A+'/restored/raw/ring.start.json')))
def dec(x):
    if type(x) is int: return x
    if type(x) is dict:
        (k,v),=x.items()
        if k=='case': return Case(v[0],v[1],dec(v[2]))
        raise ValueError(x)
    return tuple(map(dec,x))
n=0
for r in json.load(open(A+'/PANEL.json')):
    if r['cohort']=='shape': print(r['key'],[show(x) if i==1 else x for i,x in enumerate(P.run(dec(r['input'])))])
    else: n+=(P.run(dec(r['input']))[1]!=Case('homology',0,dec(r['input'][8])))
print('wrong inputs of the author refused',n)
w=json.load(open(R+'/0367/WRONG-INPUTS.json')); print('new wrong inputs',len(w),'refused',sum(not str(P.run(dec(x['input']))[1]).startswith('homology') for x in w))
# own: segment cut in two
