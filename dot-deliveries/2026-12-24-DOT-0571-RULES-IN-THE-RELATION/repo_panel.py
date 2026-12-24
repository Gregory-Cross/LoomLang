"""Supplement: every embedded E3 rule-bearing start object in explicitly bound base JSON,
outside tests/documents; exclude prior deliveries and historical other profiles."""
import panel, pathlib, json,collections
q=panel.root
def walk(x):
 if type(x)==dict:
  p=x.get('program',{});defs=p.get('definitions') if type(p)==dict else None
  if type(defs)==dict and any(type(v)==dict and 'rules'in v for v in defs.values()):
   yield x;return
  for v in x.values():yield from walk(v)
 elif type(x)==list:
  for a in x:yield from walk(a)
def items():
 seen=set();counts=collections.Counter()
 for p in sorted(q.rglob('*.json')):
  if 'dot-deliveries'in p.parts or 'cloud-deliveries'in p.parts:continue
  try:d=json.loads(p.read_bytes())
  except Exception:continue
  for j,x in enumerate(walk(d)):
   profile=x.get('context',{}).get('descriptors',{}).get('profile');counts[profile]+=1
   if '/tests/documents/'in p.as_posix() or profile not in ('a3a-pair','a3b-pair'):continue
   raw=(json.dumps(x,separators=(',',':'))+'\n').encode();h=panel.sha(raw)
   if h in seen:counts['duplicate']+=1;continue
   seen.add(h)
   yield p.relative_to(q).as_posix()+'#'+str(j),raw,x
 print('inventory',dict(counts),'supplement',len(seen),flush=True)
if __name__=='__main__':panel.main(items(),'repository-extra')
