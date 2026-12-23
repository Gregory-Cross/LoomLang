import json,pathlib,sys,argparse,resource,gzip,base64
from capture import capture,sha,strict_lines
from template import doc,encode
from compare_names import expected,diff
def enc(b):return base64.b64encode(b).decode()
def main():
 p=argparse.ArgumentParser();p.add_argument('plan',type=pathlib.Path);p.add_argument('exe',type=pathlib.Path);p.add_argument('out',type=pathlib.Path);p.add_argument('start',type=int);p.add_argument('stop',type=int);a=p.parse_args()
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
 assert sha(a.exe.read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
 root=pathlib.Path(__file__).resolve().parent
 allowed=json.loads((root/'IDENTITY-PATHS.json').read_text())
 baseline={(k,o):strict_lines((root/'baseline'/f'baseline-{k}-{o}.jsonl').read_bytes())for k in ('success','unmatched')for o in ('ordinary','linked-exact')}
 with gzip.GzipFile(filename='',mode='wb',fileobj=a.out.open('xb'),mtime=0) as arch:
  for i,line in enumerate(a.plan.open()):
   if not a.start<=i<a.stop:continue
   x=json.loads(line);role,name=x['role'],x['name'];d=doc(role,name,builtin=x.get('builtin',False),kind=x['kind']);b=encode(d)
   for obs in ('ordinary','linked-exact'):
    z,r,e=capture(a.exe.resolve(),b,d['batch']+'/'+d['start'],obs)
    answer={**x,'observer':obs,**z,'input_sha256':sha(b),'comparison':'not-run','difference':None}
    try:
     rows=strict_lines(r)
     if z['fault']:answer['comparison']='incomplete'
     elif x.get('builtin'):
      projections=[q['projection'] for q in rows if q.get('kind')=='public-projection']
      answer['comparison']='builtin-valid' if z['exit']==0 and len(projections)==1 and projections[0].get('result')==name+'.1(7)' else 'builtin-mismatch'
     elif x['expect_legal']:
      if z['exit']!=0 or e:answer['comparison']='legal-refused'
      else:
       want=expected(baseline[x['kind'],obs],role,name,allowed)
       discrepancy=diff(want,rows)
       answer['difference']=discrepancy;answer['comparison']='equal' if discrepancy is None else 'different'
     else:
      pre=(len(rows)==1 and rows[0].get('kind')=='pre-entry')
      answer['comparison']='expected-refusal' if (z['exit']==2 and not rows) or (z['exit']==0 and pre) else 'unexpected-illegal'
    except (ValueError,KeyError,TypeError,IndexError,UnicodeError) as ex:answer['comparison']='parse-or-rule-error';answer['difference']=str(ex)
    if e:answer['diagnostic']=e.decode(errors='replace')[:500]
    rec={'id':x['id'],'observer':obs,'input_b64':enc(b),'stdout_b64':enc(r),'stderr_b64':enc(e)}
    arch.write((json.dumps(rec,separators=(',',':'))+'\n').encode())
    print(json.dumps(answer,ensure_ascii=False,separators=(',',':')),flush=True)
if __name__=='__main__':main()
