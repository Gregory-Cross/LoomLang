"""Separate checker probes; no emitter, lead experiments or author checker."""
import hashlib, json, pathlib, runpy
p=pathlib.Path(__file__).parent
m=json.loads((p/'public-inputs.json').read_text())
f=next(x for x in m['files'] if x['path'].endswith('/compiler/program.c'))
raw=(p/'inputs'/f['path']).read_bytes()
assert hashlib.sha256(raw).hexdigest()==f['sha256']
checker=p/'delivery/independent.py'
assert hashlib.sha256(checker.read_bytes()).hexdigest()=='5587c269ee0323f55633d13cc35288e21fa2e21a2a4be57f2b7de4f670d1399d'
text=raw.decode()
def one(a,b):
    assert text.count(a)==1,(a,text.count(a));return text.replace(a,b)
release1='if(!a1_release(r,&f,1,false)) return M1_INVALID;'
case2='if(!a1_step(r,&f,2)) goto stop;'
case3='if(!a1_step(r,&f,3)) goto stop;'
move='if(!a1_move(r,&f,3)) goto stop;'
project='if(!a1_project(r)) { if(r->transport_stop || r->resource) goto stop; return M1_INVALID; }'
# Expected values frozen before inspecting any result. 'right' means R-equivalent,
# not necessarily membership of an independently imposed canonical C grammar.
probes=[
 ('bound-healthy','right','UNKNOWN',text),
 ('parenthesized-false','right','REJECT',one(release1,release1.replace('false','(false)'))),
 ('integer-zero-bool','right','REJECT',one(release1,release1.replace('false','0'))),
 ('parenthesized-true','right','REJECT',one('if(!a1_release(r,&f,i,true)) return M1_INVALID;','if(!a1_release(r,&f,i,(true))) return M1_INVALID;')),
 ('concatenated-prefix','right','REJECT',one('"full destination t1"','"full destination" " t1"')),
 ('remove-release','wrong','UNKNOWN',one(release1,'')),
 ('premature-case3','wrong','UNKNOWN',text.replace(case2,'@SWAP@').replace(case3,case2).replace('@SWAP@',case3)),
 ('wrong-result-cell','wrong','UNKNOWN',one(move,move.replace('&f,3','&f,2'))),
 ('missing-projection','wrong','UNKNOWN',one(project,'')),
 ('one-ticket-table','wrong','UNKNOWN',text.replace('ticket loom_a1_tickets[5]={0};','ticket loom_a1_tickets[1]={0};').replace('nodes,4,5,loom_a1_tickets','nodes,4,1,loom_a1_tickets')),
 ('early-stop','wrong','UNKNOWN',one('if(!a1_step(r,&f,0)) goto stop;','if(!a1_step(r,&f,0)) goto stop;\ngoto stop;')),
 ('short-diagnostic','wrong','REJECT',one('"full destination t1"','"full destination"')),
 ('unknown-helper','wrong','UNKNOWN',one(move,move.replace('a1_move','a1_missing_move'))),
]
inspect=runpy.run_path(str(checker))['inspect']
for name,standing,pred,s in probes:
    got,reason=inspect(s)
    print(json.dumps({'probe':name,'standing':standing,'frozen_prediction':pred,'actual':got,'reason':reason,'text_sha256':hashlib.sha256(s.encode()).hexdigest()},separators=(',',':')))
    assert got==pred,(name,pred,got)
