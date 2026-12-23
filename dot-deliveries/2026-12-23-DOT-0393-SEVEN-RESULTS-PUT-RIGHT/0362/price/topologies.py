"""Count drawn AST topology excluding literal values and fresh occurrence IDs."""
import json,sys
def pat(a):return a[0] if a[0]=='var' else ['con',a[1],a[2],[pat(c)for c in a[3]]]
def shape(d):
 out={}
 for k,z in d['program']['definitions'].items():
  def rec(s):
   a=z['sites'][s];t=a[0]
   if t in ('literal','local'):return t
   if t=='prim':return [t,a[1],a[2][0]==a[2][1],[rec(c)for c in a[2]]]
   if t=='call':return [t,a[1],[rec(c)for c in a[2]]]
   if t=='case':return [t,a[1],a[2],rec(a[3])]
   if t=='tuple':return [t,[rec(c)for c in a[1]]]
   if t=='case_of':return [t,a[2],rec(a[1]),[[j,rec(b)]for j,b in a[3]],None if a[4] is None else rec(a[4])]
   return [t,[rec(c)for c in a[1:]]]
  out[k]=[len(z['parameters']),rec(z['root']) if 'root'in z else [[list(map(pat,r['patterns'])),rec(r['body'])]for r in z['rules']]]
 return json.dumps(out,sort_keys=True)
if __name__=='__main__':
 r=list(map(json.loads,open(sys.argv[1])));print(len(set(shape(x['document'])for x in r)),len(set(x['sha256']for x in r)))
