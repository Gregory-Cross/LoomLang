"""Conservative bound on live compiled activations of a resolved graph in this card's form subset.
No execution; syntax paths only. Unknown for other form, missing definition, graph cycle."""
import json,sys
def classify(d):
 defs=d['program']['definitions'];edges={f:set() for f in defs};self_tail={}
 for f,definition in defs.items():
  sites=definition['sites'];seen=set();reuse=set()
  def scan(i,tail,onpath):
   if i in onpath:raise ValueError('site graph cycle')
   if (i,tail) in seen:return
   seen.add((i,tail));s=sites[i];t=s[0];new=onpath|{i}
   if t=='call':
    if s[1] not in defs:raise ValueError('unbound callee')
    if tail and s[1]==f:reuse.add(i)
    else:edges[f].add(s[1])
    for a in s[2]:scan(a,False,new)
   elif t=='let':scan(s[1],False,new);scan(s[2],tail,new)
   elif t=='case_of':
    scan(s[1],False,new)
    for _,a in s[3]:scan(a,tail,new)
    scan(s[4],tail,new)
   elif t=='prim':
    for a in s[2]:scan(a,False,new)
   elif t=='tuple':
    for a in s[1]:scan(a,False,new)
   elif t=='get':
    for a in s[1:]:scan(a,False,new)
   elif t=='length':scan(s[1],False,new)
   elif t not in ('literal','local'):raise ValueError('unsupported form '+t)
  scan(definition['root'],True,set())
  self_tail[f]=reuse
 return edges,self_tail
def bound(d):
 try:
  edges,reuse=classify(d);done={}
  def visit(f,path):
   if f in path:raise ValueError('reachable positive call cycle: '+f)
   if f not in done:done[f]=1+max((visit(g,path|{f}) for g in edges[f]),default=0)
   return done[f]
  n=visit(d['program']['entry'],set())
  return {'bound':n,'nonreuse_edges':{k:sorted(v)for k,v in edges.items()},'self_tail_sites':{k:sorted(v)for k,v in reuse.items()}}
 except (ValueError,KeyError,IndexError,TypeError) as e:return {'bound':'UNKNOWN','reason':str(e)}
if __name__=='__main__':
 for p in sys.argv[1:]:
  d=json.load(open(p));print(json.dumps({'start':d['start'],**bound(d)},sort_keys=True))
