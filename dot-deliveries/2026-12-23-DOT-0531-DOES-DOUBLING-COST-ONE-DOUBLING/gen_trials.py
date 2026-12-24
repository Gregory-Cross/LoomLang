from pathlib import Path
import sys,re,json
table={}
for f in sys.argv[1:]:
 for line in Path(f).read_text().splitlines():
  z=line.split()
  if len(z)>=3 and z[0].isdigit():
   ops=[]
   for a in z[3:]:
    x,op,y=re.fullmatch(r'(\d+)([+-])(\d+)',a).groups();ops.append((int(x),int(y),op))
   table[int(z[0])]=(int(z[1]),ops)
ns=[1,2,3,4,5,7,8,11,13,15,16,17,31,32,47,60,63,127,191,382]
ns=[n for n in ns if n in table]
def b(n):return max(1,n.bit_length())
def w(x,y,op):
 a,c=b(x),b(y);m=max(a,c);p=b(2*(a+c+2))
 return a+c+(m+1 if op=='+' else a)+4*p+2*(m+1)
out=[];data=[]
for n in ns:
 c,ops=table[n];a=0
 for x,y,op in ops:a+=w(x,y,op)+2
 ww=1+a if ops else 2
 vals=[1,0];steps=[]
 for x,y,op in ops:
  assert x in vals and y in vals
  z=x+y if op=='+' else max(0,x-y);assert z not in vals;vals.append(z)
  steps.append(f'({x},{y},{str(op=="+").lower()})')
 assert n==vals[-1] or n==1
 assert sum(b(z) for z in vals[2:])==c
 # source uses constants as metaprogram list only; generated Expr contains .nat 0/1 only.
 out.append(f'({n},⟨{ww},{c}⟩,[{",".join(steps)}])')
 data.append(dict(n=n,C=c,W=ww,steps=ops))
Path('q0531/delivery/TRIALS.json').write_text(json.dumps(data,indent=2)+'\n')
print('def cases : List (Nat × Pair × List (Nat × Nat × Bool)) := [\n  '+',\n  '.join(out)+'\n]')
