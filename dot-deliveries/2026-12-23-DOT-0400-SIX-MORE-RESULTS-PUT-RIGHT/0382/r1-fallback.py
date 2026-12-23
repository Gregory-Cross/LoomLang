import importlib.util,sys,json,copy,base64
from pathlib import Path
p=Path(__file__).resolve().parent/'r1-tests.py'
sp=importlib.util.spec_from_file_location('r1_tests',p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
D=p.parent
def emit(v):return int(v)if v.isdigit()else v
def model():
 _,stored=m.baseline();out=[];panel=[]
 for i in range(1,9):
  key=f'L{i:02}';a=stored[key+'-valid-old'];b=stored[key+'-valid-new']
  old=m.Meter(a);arg=old.val(a['admissions']['input'])
  assert type(arg)==tuple
  variants=[('first-natural',(7,)+arg[1:]),('first-empty',((),)+arg[1:]),('first-truth',(m.Case('truth',1,()),)+arg[1:])]
  if len(arg)==2:
   w=() if type(arg[1])==int else 7
   variants += [('second-wrong',(arg[0],w)),('both-wrong',(7,w))]
  for vtag,vs in variants:
   rows=[];docs=[]
   for mode,d in [('old',a),('new',b)]:
    k='R1-'+key+'-'+vtag+'-'+mode;s=m.start(d,vs,k);v,price,err,fb=m.modelstart(s)
    assert err is None
    z=m.Meter(s);vv=m.show(z.result(s['program']['entry'],[z.val(s['admissions']['input'])]));assert vv==v and z.price()==price
    rows.append(dict(mode=mode,result=v,price=price,matched=z.rules,fallback=z.fallback))
    docs.append(s)
   old,new=rows
   law=(old['result']==new['result'] and old['price'][1]==new['price'][1] and old['price'][0]-new['price'][0]==new['matched'])
   out.append(dict(key=key+'-'+vtag,rows=rows,law=law))
   # One wrong-kind family per function; second-argument failure in every binary function.
   if vtag in ('first-empty','second-wrong'):
    for z,s in zip(rows,docs):
     panel.append(dict(key=s['start'],cohort='new-control',observer='ordinary',input_b64=base64.b64encode(m.enc(s)).decode(),expect=dict(status=0,paid=z['price'][:2],projection={'result':emit(z['result'])},selections=None,extra={}),expected_model=z))
 (D/'R1-FALLBACK-MODEL.jsonl').write_bytes(b''.join(m.enc(x)for x in out))
 (D/'R1-FALLBACK-PLAN.jsonl').write_bytes(b''.join(m.enc(x)for x in panel))
 print('model pairs',len(out),'law',sum(x['law']for x in out),'native starts',len(panel))
def native():
 with (D/'R1-FALLBACK-NATIVE.jsonl').open('x',buffering=1)as f:
  for a in map(json.loads,(D/'R1-FALLBACK-PLAN.jsonl').read_text().splitlines()):
   got,raw,err=m.native(a);z=a['expected_model']
   # Count from observed full selection records against target definitions
   # and fallbackRoot body names in the actual supplied graph.
   s=json.loads(base64.b64decode(a['input_b64']))
   defs=s['program']['definitions']; cnt=fb=0
   for e in got['selection_records']:
    target=e['target'];d=defs[target]
    if e.get('selection')!='matched' or not any(r['body']=='fallbackRoot'for r in d.get('rules',[])):continue
    b=d['rules'][e['selected']['rule']]['body']
    if b=='fallbackRoot':fb+=1
    elif target in ('frac_magpack','frac_z_add','frac_z_cmp','frac_z_main','frac_z_mul','frac_z_neg','frac_z_size','frac_z_sub','frac_z_mainRules'):cnt+=1
   got.update(actual_matched=cnt,actual_fallback=fb,model_counts_match=cnt==z['matched'] and fb==z['fallback'])
   f.write(m.enc(got).decode())
   print(got['key'],got['match'],got['model_counts_match'],flush=True)
if __name__=='__main__':model()if sys.argv[1]=='model'else native()
