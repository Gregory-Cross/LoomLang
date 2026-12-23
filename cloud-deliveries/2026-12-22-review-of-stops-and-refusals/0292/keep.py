"""python3 -B keep.py REF SHARED DELIVERY OWNDIR : writes KEEP.jsonl; every expected value is read from a run that norm.page and the hand values accepted."""
import sys,json,hashlib
REF,SH,DEL,OWN=sys.argv[1:5]; sys.path.insert(0,SH); sys.dont_write_bytecode=True
import ref; from norm import *
K=[('S015','a stop after the commit of an inner ruled call while the enclosing call keeps an earlier argument'),
('S050','a hold stop in the second of two calls of one wrapper: visit 2 of a site that is no jump, a tuple waits with one field done'),
('U017','a stop after the commit of a self jump whose heads would all fail: one matcher line, not two, and no failure'),
('C001','work short at a ruled call, before-quote: the stop comes first, no matcher line'),
('C005','the same grant, hold: the work refusal comes first, one line unreached'),
('RejectQ','a head rejected at its second parameter with a binding discarded, the next head chosen; stop at the second read of its body'),
('TwoK','two open subjects over a ruled call: two cuts, inner first'),
('ArmInH','a stop at a ruled call inside a selected arm: the arm\'s own analysis is closed, only the outer subject is cut'),
('JumpK','second visit through a self jump in a selected arm of a ruled definition, inside an open subject of the caller: no frame or cut of the replaced turns'),
('ArgSubH','a stop at a formation in the argument of a ruled call in an open subject: held pair (3,2), released once'),
('NestH','one site open twice: the inner event is visit 1 (CALL.md:3, :13). The author\'s two models would stop at the outer one'),
('AddCH','construction short by 1 at a sum in a rule\'s body, hold asked: only the work hold is taken and released, the refusal comes first')]
A={}
for f,src in((DEL+'/STARTS.jsonl','STARTS.jsonl of the author\'s delivery'),(OWN+'/OWN-DOCS.jsonl','OWN-DOCS.jsonl')):
    for i,l in enumerate(open(f,'rb'),1): A[json.loads(l)['start']]=(src,i,l.rstrip(b'\n'))
with open(OWN+'/KEEP.jsonl','w') as out:
    for n,why in K:
        src,line,b=A[n]; d=json.loads(b); e,o,_=ref.run(REF,b,'linked-exact'); R=ref.records(o); page(d,R,'linked-exact'); s=summary(d,R)
        x=dict(name=n,why=why,file=src,line=line,sha256_of_line_without_LF=hashlib.sha256(b).hexdigest(),exit=e,ending=s['ending'],result=s['result'],W=s['spent'][0],C=s['spent'][1],paid=s['paid'],stop_place=s['place'],after=s.get('after'),outstanding_at_stop=s.get('outstanding'),deficits=s.get('deficits'),cuts=s['cuts'],matcher_lines=s['match'],linked=s['linked'])
        out.write(json.dumps(x,ensure_ascii=False)+'\n'); print(n,x['ending'],x['after'] or '',x['paid'],[x['W'],x['C']],x['stop_place'],x['matcher_lines'],[c[1] for c in x['cuts']])
