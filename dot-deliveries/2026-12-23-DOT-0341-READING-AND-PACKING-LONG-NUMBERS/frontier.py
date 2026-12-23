from run_common import *
sys.set_int_max_str_digits(0)
WIDTHS=[128,512,2048,8192,32768,65536,131072,262144,524288,1000000]
def rawdoc(w):
 doc={'batch':'Dot0341','start':f'ten-{w}','context':{'admission':'A0','admission_map':'M0','build':'B0','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':f'P{w}','schedule':'no-external-interruption','scope':'serial-root'},'builtin_pool':['e','none'],'declarations':[],'pool':{'e':['tuple',[]],'none':['case','option',2,0,'e'],'x':(1<<w)-1,'zero':0},'admissions':{'h0':'x'},'offered':['h0'],'grant':{'W':30*w+1000,'C':4*w+100},
      'program':{'entry':'d','definitions':{'d':{'parameters':['p'],'root':'l0','sites':{
      'l0':['let','a0','l1'],'a0':['prim','add',['x0','z0']],'x0':['local','d.p'],'z0':['literal','zero'],
      'l1':['let','a1','a2'],'a1':['prim','add',['x1','z1']],'x1':['local','d.l0'],'z1':['literal','zero'],
      'a2':['prim','add',['x2','z2']],'x2':['local','d.l1'],'z2':['literal','zero']}}}},'selection':['d','a2',1]}
 return json.dumps(doc,separators=(',',':')).encode()
def freeze():
 rows=[];dr=WORK/'frontier-inputs';dr.mkdir(exist_ok=True)
 for w in WIDTHS:
  b=rawdoc(w);f=dr/f'{w}.json';f.write_bytes(b);rows.append(dict(width=w,file=f.name,bytes=len(b),sha256=sha(b),expected_decimal_sha256=sha(str((1<<w)-1).encode()),paid_events=10,ordinary_reps=3))
 (WORK.parent/'delivery/FRONTIER-INPUTS.json').write_text(json.dumps(rows,indent=2)+'\n')
def main(tag):
 rows=json.loads((WORK.parent/'delivery/FRONTIER-INPUTS.json').read_bytes());exe=WORK/f'{tag}-regular/evaluator'
 log=WORK/'frontier.jsonl';done={(x['tag'],x['width'],x['rep']) for x in map(json.loads,log.read_text().splitlines())} if log.exists() else set()
 for_test=[]
 for row in rows:
  for i in range(3):
   if (tag,row['width'],i) not in done:for_test.append((row,i))
 with log.open('a',buffering=1) as f:
  for row,i in for_test:
   if (WORK/'STOP_AFTER_GROUP').exists():raise SystemExit('checkpoint')
   w=row['width'];b=(WORK/'frontier-inputs'/row['file']).read_bytes();assert sha(b)==row['sha256']
   with LOCK.open('ab') as lk:
    fcntl.flock(lk,fcntl.LOCK_EX);st,body,err=capture([str(exe),f'Dot0341/ten-{w}','ordinary','program-stdin',str(len(b))],b,timeout=5.0)
   time.sleep(.015)
   complete=st['exit']==0 and not st['capped'] and not err
   events=None;correct=None;classification='incomplete';counts={}
   if complete:
    try:
     rr=[json.loads(ln) for ln in body.splitlines()]
     pe=[x for x in rr if x['kind']=='private-event'];events=sum(x['committed_prefix_after']-x['committed_prefix_before'] for x in pe)
     proj=[x['projection'] for x in rr if x['kind']=='public-projection']
     if len(proj)==1 and 'result' in proj[0]:
      classification='return';v=proj[0]['result'];correct=v==(1<<w)-1 if type(v)==int else v==str((1<<w)-1)
     else:classification='nonreturn'
     from collections import Counter
     counts=dict(Counter(x['kind'] for x in rr))
    except (ValueError,KeyError,TypeError):classification='parse-error'
   f.write(json.dumps(dict(tag=tag,width=w,rep=i,input_sha256=row['sha256'],**st,stdout_bytes=len(body),stdout_sha256=sha(body),stderr_bytes=len(err),stderr_sha256=sha(err),
     complete=complete,classification=classification,paid_events=events,correct=correct,counts=counts,within5=complete and classification=='return' and correct and events==10 and st['wall_s']<=5.0),separators=(',',':'))+'\n')
if __name__=='__main__':
 if sys.argv[1]=='freeze':freeze()
 else:main(sys.argv[1])
