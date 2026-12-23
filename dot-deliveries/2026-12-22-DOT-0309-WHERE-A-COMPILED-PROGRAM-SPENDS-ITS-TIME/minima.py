import pathlib,sys,argparse,json,hashlib
from benchgen import doc,enc
from driver import gate
P=pathlib.Path
ap=argparse.ArgumentParser()
for x in ('root','work','includes','reference'):ap.add_argument('--'+x,type=P,required=True)
ap.add_argument('--lock',required=True)
a=ap.parse_args()
for x in ('root','work','includes','reference'):setattr(a,x,getattr(a,x).resolve())
a.lock=str(P(a.lock).resolve());a.work.mkdir(exist_ok=True);a.buildlog=a.work/'BUILD.jsonl'
# Separate min-control subtree with no duplicate measured IDs.
panel=a.work/'panel';panel.mkdir(exist_ok=True)
sizes={'chain':(1,2),'live':(1,2),'equal':(1,2),'deep':(2,3),'wide':(4,8)}
for f,ss in sizes.items():
 for n in ss:
  p=panel/f'{f}-{n}.json';p.write_bytes(enc(doc(f,n)))
  assert gate(p,a),(f,n)
print('All ten small separating program records match')
