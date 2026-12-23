"""Independent generator/oracle: exact integers and isqrt, no E3 checker logic."""
from math import isqrt
from pathlib import Path
import json,hashlib,csv,sys
from checker import Case, pack, unpack, encode,compile_program,start,Meter,OverWork,show
P=Path(__file__).resolve().parent
def period(d):
 a=isqrt(d)
 if a*a==d:return a,()
 m,q,c=0,1,a;res=[]
 for _ in range(2*d+2):
  m=c*q-m;t=d-m*m
  assert t>0 and t%q==0;q=t//q;c=(a+m)//q
  res.append((m,q,c))
  if c==2*a:
   assert (m,q)==(a,1);return a,tuple(res)
 raise AssertionError('period cap')
def solve(d):
 """Find first ±1 by signed norm, not period parity or squaring."""
 a=isqrt(d)
 if a*a==d:return None,None
 m,q,c=0,1,a;P0,P1,Q0,Q1=0,1,1,0;neg=None
 for j in range(4*d+4):
  X,Y=c*P1+P0,c*Q1+Q0
  P0,P1,Q0,Q1=P1,X,Q1,Y
  norm=X*X-d*Y*Y
  if norm==-1 and neg is None:neg=(X,Y)
  if norm==1:return (X,Y),neg
  m=c*q-m;q=(d-m*m)//q;c=(a+m)//q
 raise AssertionError('solve cap')
def make(d,mode):
 a,per=period(d);positive,negative=solve(d)
 if positive is None:return (d,0,0,mode,a,per)
 if mode==0:x,y=positive
 elif mode==1:x,y=negative
 else:x=y=0
 return (d,x,y,mode,a,per)
def square(d,x,y):return x*x+d*y*y,2*x*y
def sha(b):return hashlib.sha256(b).hexdigest()
def panel():
 out=[]
 def add(key,v,expect,cohort):out.append(dict(key=key,input=pack(v),expected=expect,cohort=cohort))
 for d in range(1,201):
  a=isqrt(d);pos,neg=solve(d)
  if pos is None:add(f'square-{d}',(d,1,1,0,a,()),'refuse','square');continue
  v=make(d,0);add(f'positive-{d}',v,'pell.0(⟨⟩)','positive')
  assert pos==v[1:3] and pos[0]*pos[0]-d*pos[1]*pos[1]==1
  if neg is not None:
   z=make(d,1);assert neg==z[1:3] and neg[0]*neg[0]-d*neg[1]*neg[1]==-1
   add(f'negative-{d}',z,'pell.1(⟨⟩)','negative')
  else:add(f'none-{d}',make(d,2),'pell.2(⟨⟩)','none')
  x,y=v[1:3];xx,yy=square(d,x,y);assert xx*xx-d*yy*yy==1
  add(f'second-{d}',(d,xx,yy,*v[3:]),'refuse','second')
  add(f'wrong-x-{d}',(d,x+1,*v[2:]),'refuse','wrong-x')
 # Targeted late/malformed evidence controls, including repeated period and false absence.
 def replace(v,k,z):return v[:k]+(z,)+v[k+1:]
 for d in (2,3,13,23,61):
  v=make(d,0);per=v[-1];a=v[-2];p=per[-1]
  for j,val in enumerate(p):
   add(f'late-field-{d}-{j}',replace(v,5,per[:-1]+(replace(p,j,val+1),)),'refuse','late-row')
  add(f'short-{d}',replace(v,5,per[:-1]),'refuse','truncated')
  add(f'repeat-{d}',replace(v,5,per+per),'refuse','repeat')
  add(f'bad-root-{d}',replace(v,4,a+1),'refuse','root-floor')
  add(f'extra-row-field-{d}',replace(v,5,per[:-1]+(p+(0,),)),'refuse','shape')
  add(f'bad-row-kind-{d}',replace(v,5,per[:-1]+(Case('truth',0,()),)),'refuse','shape')
  add(f'bad-denom-{d}',replace(v,5,per[:-1]+(replace(p,1,0),)),'refuse','zero-denom')
  add(f'bad-mode-{d}',replace(v,3,3),'refuse','mode')
  pos,neg=solve(d)
  if neg:
   add(f'false-none-{d}',replace(make(d,2),3,2),'refuse','parity')
   x,y=neg; xx,yy=square(d,x,y); xxx=xx*x+d*yy*y;yyy=xx*y+yy*x
   assert xxx*xxx-d*yyy*yyy==-1
   add(f'negative-third-{d}',(d,xxx,yyy,1,a,per),'refuse','negative-third')
  else:add(f'false-neg-{d}',replace(v,3,1),'refuse','parity')
 add('zero',(0,1,1,0,0,()),'refuse','zero')
 add('empty',(),'refuse','shape')
 add('non-tuple',7,'refuse','shape')
 v=make(13,0)
 add('root-extra',v+(0,),'refuse','shape')
 add('root-missing',v[:-1],'refuse','shape')
 for i in range(5):add(f'non-natural-{i}',replace(v,i,()),'refuse','shape')
 add('period-kind',replace(v,5,7),'refuse','shape')
 add('none-nonsentinel',replace(make(3,2),1,1),'refuse','shape')
 assert len({r['key'] for r in out})==len(out)
 return out
def check_pred(r,doc,cap=None):
 v=unpack(r['input']);m=Meter(doc,cap)
 try:
  got=show(m.run(v));good=(got==r['expected'] if r['expected']!='refuse' else not got.startswith('pell.'))
  raw=encode(start(doc,v,m.W,m.C,r['key']))
  return {**r,'out':got,'W':m.W,'C':m.C,'E':m.E,'rows':dict(sorted(m.rows.items())),'sha256':sha(raw),'bytes':len(raw),'match':good,'status':'MODEL_RETURN'}
 except OverWork as ex:
  w,c,e,reqw,reqc,row=ex.args[0]
  return {**r,'status':'MODEL_WORK_CAP','paid_prefix_W':w,'paid_prefix_C':c,'commits':e,'next_quote':[reqw,reqc],'row':row,'prefix_plus_quote':w+reqw}
def main():
 doc=compile_program();assert encode(doc)==(P/'PROGRAM.json').read_bytes()
 rows=panel()
 (P/'PANEL.json').write_bytes(encode(rows))
 # Fixed 1..200 brute force smallest for y bound; never call a brute limit conclusion.
 brute=0;unknown=0
 for d in range(2,201):
  pp,nn=solve(d)
  if pp is None:continue
  Y=pp[1]
  for y in range(1,min(Y,100000)+1):
   s=isqrt(d*y*y+1)
   if s*s==d*y*y+1:assert (s,y)==pp;break
  else:unknown+=1;continue
  brute+=1
 print('brute <=100000 found first',brute,'bound without hit',unknown)
 with (P/'PREDICTIONS.jsonl').open('w') as f:
  for i,r in enumerate(rows):
   p=check_pred(r,doc);assert p['match'],p
   f.write(json.dumps(p,ensure_ascii=False,separators=(',',':'))+'\n')
   if i%100==0:print('model',i,len(rows),flush=True)
 print('model cases',len(rows))
 with (P/'TABLE.csv').open('w',newline='') as f:
  w=csv.writer(f);w.writerow(['d','status','period','x','y','x_decimal_digits','y_decimal_digits','x_bits','y_bits','negative_status','negative_x','negative_y','W_plus','C_plus','E_plus','W_sister','C_sister','E_sister'])
  preds={r['key']:r for r in map(json.loads,(P/'PREDICTIONS.jsonl').read_text().splitlines())}
  for d in range(1,201):
   pos,neg=solve(d)
   if pos is None:
    r=preds[f'square-{d}'];w.writerow([d,'square',0,'','','','','','outside','','',r['W'],r['C'],r['E'],'','','']);continue
   x,y=pos;z=preds[f'positive-{d}'];s=preds[f'negative-{d}' if neg else f'none-{d}'];a,per=period(d)
   assert (len(per)%2==1)==(neg is not None)
   w.writerow([d,'nonsquare',len(per),x,y,len(str(x)),len(str(y)),x.bit_length(),y.bit_length(),'exists' if neg else 'none',*(neg or ('','')),z['W'],z['C'],z['E'],s['W'],s['C'],s['E']])
if __name__=='__main__':
 sys.setrecursionlimit(50000);sys.set_int_max_str_digits(0);main()
