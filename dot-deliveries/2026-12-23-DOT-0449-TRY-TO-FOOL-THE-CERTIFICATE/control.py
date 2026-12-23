"""Frozen checker controls, no compiler or runtime execution."""
import pathlib,json,hashlib,collections
import checker as new,checker_original as old
D=pathlib.Path(__file__).resolve().parent
P=next((D.parent/'inputs/dot-deliveries').glob('*0438*'))
def sha(x):return hashlib.sha256(x).hexdigest()
def run(doc,raw):
    a,b=old.check(doc,raw),new.check(doc,raw)
    return {'old':a,'repaired':b,'bytes':len(raw),'sha256':sha(raw)}
results=[]
for q in sorted((P/'EXAMPLES').glob('*.c')):
    d=json.loads(q.with_suffix('.json').read_bytes()); s=q.read_bytes()
    variants=[
      ('original',s,True),
      ('double-space',s.replace(b'ticket loom_a1_tickets',b'ticket  loom_a1_tickets',1),True),
      ('tab-space',s.replace(b'ticket loom_a1_tickets',b'ticket'+bytes([9])+b'  loom_a1_tickets',1),True),
      ('split-identifier',s.replace(b'a1_step',b'a1_ step',1),False),
      ('join-identifier',s.replace(b'ticket loom',b'ticketloom',1),False),
      ('split-punctuation',s.replace(b'++i',b'+ +i',1),False),
      ('changed-literal',s.replace(b'empty read source root',b'empty read  source root',1),False),
      ('comment',s.replace(b'ticket loom',b'ticket /* x */loom',1),False),
      ('line-splice',s.replace(b'ticket loom',b'ticket '+bytes([92,10])+b'loom',1),False),
      ('new-directive',b'#define LOCAL ADD'+bytes([10])+s,False),
      ('trigraph',s.replace(b'ticket loom',b'ticket ??/loom',1),False),
      ('newline',s.replace(b'ticket loom',b'ticket'+bytes([10])+b'loom',1),False),
      ('extra-gap',s.replace(b'if(!',b'if( !',1),False)]
    for key,raw,expect in variants:
        assert raw!=s or key=='original',(key,q.name)
        r=run(d,raw)
        assert r['repaired'][0]==expect,(q,key,r)
        results.append({'id':q.stem,'variant':key,'expected':expect,**r})
for q in sorted((P/'MUTANTS').glob('*.wrong.c')):
    d=json.loads(q.with_name(q.name.replace('.wrong.c','.doc.json')).read_bytes())
    r=run(d,q.read_bytes());assert not r['old'][0] and not r['repaired'][0],q
    results.append({'id':q.stem,'variant':'historical wrong','expected':False,**r})
docs=[json.loads(l) for l in (P/'DOCS.jsonl').read_bytes().splitlines()]
for d in docs:
    raw=('\n'.join(new.required_lines(d))+'\n').encode('ascii')
    r=run(d,raw);assert r['repaired'][0] and r['old'][0]
    results.append({'id':d['start'],'variant':'canonical self-control','expected':True,**r})
print(collections.Counter((x['variant'],x['repaired'][0]) for x in results))
(D/'CONTROLS.jsonl').write_text(''.join(json.dumps(r,sort_keys=True)+'\n' for r in results))
