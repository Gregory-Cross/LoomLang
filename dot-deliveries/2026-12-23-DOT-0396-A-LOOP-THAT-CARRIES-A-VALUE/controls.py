from loops import *
from programs import *
import json
P=Path(__file__).parent
def simple(body):return {'main':F('n',body)}
def direct():
 f=['for','i','s',V('n'),L(7),A(V('s'),L(1))]
 wfalse=['while','s',L(7),K(1),'order',2,V('s')]
 wtrue=['while','s',L(7),K(2),'order',2,V('s')]
 self_=Q(K(2),'order',2,C('main',V('n')),V('n'))
 return [
 ('zero',simple(f),0,(3,0),'return',[3,0],7),
 ('count-exact',simple(f),1,(39,5),'return',[39,5],8),
 ('count-turn-cut',simple(f),1,(4,5),'stop',[3,0],'for.turn'),
 ('count-body-cut',simple(f),1,(5,1),'stop',[5,1],'local'),
 ('count-work-cut',simple(f),1,(38,5),'stop',[7,1],'add'),
 ('count-construction-cut',simple(f),1,(39,4),'stop',[7,1],'add'),
 ('count-wrong',simple(f),(),(5,0),'return',[5,0],serial(NONE)),
 ('count-huge',simple(f),2**100,(3,0),'stop',[3,0],'for.turn'),
 ('while-false',simple(wfalse),0,(3,0),'return',[3,0],7),
 ('while-turn-cut',simple(wtrue),0,(3,0),'stop',[3,0],'while.turn'),
 ('while-body-cut',simple(wtrue),0,(4,0),'stop',[4,0],'local'),
 ('while-next-test-cut',simple(wtrue),0,(5,0),'stop',[5,0],'literal'),
 ('self-repeat',simple(self_),7,(4,0),'stop',[4,0],'literal'),
 ('model-cap',simple(f),100,(100000,100000),'incomplete',[5,1],None)]
# Freeze every predicted cut from complete prior trace before subsequent run.
pred=[]
for r in map(json.loads,(P/'RESULTS.jsonl').read_text().splitlines()):
 t,m=r['task'],r['mode'];d=json.loads((P/'programs'/f'{t}-{m}.json').read_text());W,C0=r['paid']
 tr=list(map(json.loads,(P/'traces'/f'{t}-{m}.jsonl').read_text().splitlines()))
 for tag,g in [('exact',(W,C0)),('more',(W+1,C0+1)),('work-less',(W-1,C0)),('construction-less',(W,C0-1)),('both-less',(W-1,C0-1))]:
  paid=[0,0];k='return';event=None;axis=None
  for q in tr:
   if q.get('kind')!='event':continue
   price=q['debit'];left=[g[0]-paid[0],g[1]-paid[1]]
   if any(x>y for x,y in zip(price,left)):
    k='stop';event=q['event'];axis='work' if price[0]>left[0] else 'construction';break
   paid=[x+y for x,y in zip(paid,price)]
  pred.append({'task':t,'mode':m,'tag':tag,'grant':g,'kind':k,'paid':paid,'event':event,'axis':axis,'result':r['result'].get('result') if k=='return' else None})
(P/'CUT-PREDICTIONS.json').write_text(json.dumps(pred,separators=(',',':'))+'\n')
(P/'DIRECT-PREDICTIONS.json').write_text(json.dumps([dict(key=k,defs=d,arg=serial(a),grant=g,kind=kind,paid=paid,expected=e) for k,d,a,g,kind,paid,e in direct()],separators=(',',':'))+'\n')
if __name__=='__main__':
 with open(P/'CUT-RESULTS.jsonl','w') as f:
  for q in pred:
   d=json.loads((P/'programs'/f'{q["task"]}-{q["mode"]}.json').read_bytes());m=LoopMeter(d['definitions'],q['grant'],trace=True);r=m.run(pack(d['input']))
   exact=r['kind']==q['kind'] and m.paid==q['paid'] and (r.get('result')==q['result'] if r['kind']=='return' else r.get('event',{}).get('event')==q['event'] and r.get('axis')==q['axis'])
   print(json.dumps({'prediction':q,'result':r,'paid':m.paid,'exact':exact,'turns':m.turns},separators=(',',':')),file=f)
 with open(P/'DIRECT-RESULTS.jsonl','w') as f:
  for k,d,a,g,kind,paid,e in direct():
   m=LoopMeter(d,g,cap=5 if k=='model-cap' else 100000,trace=True);r=m.run(a)
   exact=r['kind']==kind and m.paid==paid and (r.get('result')==e if kind=='return' else r.get('event',{}).get('event')==e if kind=='stop' else True)
   print(json.dumps({'key':k,'expect_kind':kind,'expect_paid':paid,'expect':e,'result':r,'paid':m.paid,'exact':exact,'semantic_pass':exact and kind!='incomplete','peak':m.peak,'trace':m.trace},separators=(',',':')),file=f)
   print(k,exact,r['kind'],m.paid)
