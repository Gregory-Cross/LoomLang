"""Narrow display translation for the two tutorial specimens; not card 0307."""
import json,pathlib,hashlib
d=pathlib.Path('q0337/delivery')
for n in ('tuple','cut'):
 for o in ('ordinary','linked-exact'):
    raw=(d/f'{n}-{o}-old.jsonl').read_bytes()
    r=[json.loads(l) for l in raw.splitlines()]
    assert len(r)==4
    e=r[2];f=e['fragments']
    assert r[0]['event']=='entry' and r[1]['event']=='local' and e['event']=='tuple'
    if n=='tuple':
      assert f[3]['phase']=='Stage' and f[3]['interned'] is False and f[3]['reference']==['formed',1] and f[3]['slots']==['two']
      assert f[4]['phase']=='Commit' and f[4]['publication']['interned'] is False and f[4]['publication']['reference']==['formed',1] and f[4]['publication']['slots']==['two']
      assert raw.count(b'"interned":false,')==2
      del f[3]['interned'];del f[4]['publication']['interned']
      translated=raw.replace(b'"interned":false,',b'')
      assert e['event_debit']==[4,2] and e['settled']==[0,0] and e['committed_pair']==[6,2]
      assert r[3]['projection']['result']=='⟨2⟩'
    else:
      assert b'interned' not in raw and b'formed' not in raw
      translated=raw
      assert e['event_debit']==[0,0] and e['settled']==[4,1] and e['deficits']==[0,1] and e['requested']==[4,2]
      assert e['committed_pair']==[2,0] and r[3]['projection']['stop']['axis']=='construction'
    assert r==[json.loads(l) for l in translated.splitlines()] and b'interned' not in translated
    if o=='linked-exact':
      assert r[3]['projection']['available']==([0,0] if n=='tuple' else [4,1])
      assert r[3]['projection']['selected_debit']==([4,2] if n=='tuple' else [0,0])
    else:
      assert 'available' not in r[3]['projection'] and 'selected_debit' not in r[3]['projection']
    (d/f'{n}-{o}.jsonl').write_bytes(translated)
    print(n,o,len(translated),hashlib.sha256(translated).hexdigest(), 'removed',len(raw)-len(translated),'bytes')
