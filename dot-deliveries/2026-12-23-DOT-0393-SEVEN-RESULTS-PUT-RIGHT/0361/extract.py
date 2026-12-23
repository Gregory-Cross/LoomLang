"""Copy deterministic transitive closure. Entry is selected explicitly.
extract.py LIBRARY ENTRY OUT [NAME...] [--into MINE.json]
With --into, OUT is MINE with the closure added: MINE keeps its entry and every other member; two different
definitions of one name, or two counts of one choice, are refused; pool values already in MINE keep MINE's label."""
import json,sys,pathlib
from integrate import extract,encode,INT_PUBLIC,FRAC_OLD
def merge(mine,part):
 x=json.loads(json.dumps(mine));defs=x['program']['definitions'];pool=x['pool']
 add=json.loads(json.dumps(part['program']['definitions']))
 def content(p,k):
  v=p[k]
  if type(v)==list and v[0]=='tuple':return json.dumps(['tuple',[content(p,y) for y in v[1]]])
  if type(v)==list and v[0]=='case':return json.dumps(['case',v[1],v[2],v[3],content(p,v[4])])
  if type(v)==list and v[0]=='natural':v=int(v[2][::-1],2)
  return json.dumps(v)
 have={content(pool,k):k for k in pool};label={}
 def place(k):
  if k in label:return label[k]
  c=content(part['pool'],k);v=json.loads(json.dumps(part['pool'][k]))
  if c not in have:
   if type(v)==list and v[0]=='tuple':v[1]=[place(y) for y in v[1]]
   if type(v)==list and v[0]=='case':v[4]=place(v[4])
   n=k
   while n in pool:n='lib_'+n
   pool[n]=v;have[c]=n
  label[k]=have[c];return label[k]
 for k in part['pool']:place(k)
 for k,d in add.items():
  for s in d['sites'].values():
   if s[0]=='literal':s[1]=label[s[1]]
  if k in defs and defs[k]!=d:raise ValueError('your program already has another definition named '+k)
  defs[k]=d
 ds=x['declarations'];ds=[list(z) for z in (ds.items() if type(ds)==dict else ds)];count=dict(ds)
 for k,c in part['declarations']:
  if k not in count:ds.append([k,c]);count[k]=c
  elif count[k]!=c:raise ValueError('your program declares %s with another count'%k)
 x['declarations']=ds
 return x
if __name__=='__main__':
 args=sys.argv[1:];mine=None
 if '--into' in args:
  i=args.index('--into');mine=json.loads(pathlib.Path(args[i+1]).read_text());del args[i:i+2]
 p=pathlib.Path(args[0]);entry=args[1];out=pathlib.Path(args[2]);wanted=args[3:] or [entry]
 x=extract(json.loads(p.read_text()),wanted,entry)
 private=sorted(set(wanted)-set(INT_PUBLIC)-{'frac_'+k[2:] for k in FRAC_OLD})
 if private:print('not public, no guard on the input: '+' '.join(private),file=sys.stderr)
 if mine is not None:x=merge(mine,x)
 with out.open('xb') as f:f.write(encode(x))
