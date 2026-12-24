"""Freeze 40 ordinary public benign offers, no output/expected records read."""
from pathlib import Path
import hashlib,json,sys,runpy
sys.set_int_max_str_digits(0)
w=Path(sys.argv[1]);tree=w/'tree';out=w/'starts';out.mkdir()
H=lambda b:hashlib.sha256(b).hexdigest()
cat=json.loads((tree/'examples/catalogue.json').read_text());assert len(cat)==15
mk=runpy.run_path(str(tree/'examples/run.py'))['make_start'];plan=[]
def add(name,b,expect,group,source,long=False):
 p=out/(name+'.json');p.write_bytes(b);plan.append(dict(name=name,source=source,group=group,expected=expect,start_sha=H(b),bytes=len(b),long=long,observer='ordinary'))
for i,row in enumerate(cat):
 p=tree/'examples'/row['name'];program=json.loads((p/'program.json').read_bytes());answers=json.loads((p/'answers.json').read_bytes())
 for n in (1,2) if i<8 or i==14 else (1,):
  f=f'input-{n}.json';x=json.loads((p/f).read_bytes());a=next(a for a in answers if a['input']==f)
  _,b,_=mk(program,row['kind'],x,'a4-pair')
  add('shelf-'+row['name']+'-'+str(n),b,a['ending'],'shelf','examples/'+row['name']+'/'+f,i==14 and n==2)
test=tree/'compiler/m2/editions/E4/tests'
names=[l.split('\t',1)[0] for l in (test/'SET.tsv').read_text().splitlines()[1:]]
bs=(test/'starts.jsonl').read_bytes().split(b'\n')[:-1];assert len(names)==len(bs)
panel=[('all-funded','result'),('all-short-before-quote','stop'),('all-mul-hold','stop'),('all-near-commit','stop'),('div0-9-0-wc','stop'),('shl-zero-paid-exactly','result'),('shl-zero-work-short','stop'),('bare-none-bound-by-a-let','result'),('report-no-W','report'),('report-not-covered','report'),('length-short-of-both','stop'),('unmatched-or-l','failure')]
for n,e in panel:add('e4-'+n,bs[names.index(n)]+b'\n',e,'e4','final E4 tests/SET.tsv:'+n)
p=tree/'examples/01-add-and-budget';program=json.loads((p/'program.json').read_bytes())
for width in [128,512,2048,4096]:
 x=(1<<(width-1))+17;assert x.bit_length()==width
 _,b,_=mk(program,'value',{'data':x,'grant':{'W':10**7,'C':10**6}},'a4-pair')
 # Store public expected huge result as exact decimal SHA+width, not huge raw record
 add('long-'+str(width),b,{'result_decimal_sha256':H(str(x+2).encode()),'bit_width':(x+2).bit_length()},'long','examples/01-add-and-budget/program.json modified data only',True)
assert len(plan)==40
(w/'PLAN.json').write_text(json.dumps(plan,indent=2)+'\n')
print('40 starts:',[(g,sum(x['group']==g for x in plan)) for g in ['shelf','e4','long']])
