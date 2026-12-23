import json,math,re,pathlib
d=pathlib.Path(__file__).resolve().parent
m={r['name']:r for r in json.loads((d/'GENERATED-BINDINGS.json').read_text())}
num=0
for name in ['CONSTANTS','FRONTIER']:
 for r in map(json.loads,(d/(name+'.jsonl')).read_text().splitlines()):
  k=r['name'];x=r.get('compiled',{});p=(x.get('projection')or{}).get('projection',{});got=p.get('result')
  if k not in m or got is None:continue
  if 'expected_floor' in m[k]:
   f=str(m[k]['expected_floor']);s=got.removeprefix('⟨').removesuffix('⟩').split(',');assert len(s)==5 and s[0]=='1' and s[-2:]==[f,f],(k,s[0]);num+=1;print(k,'PASS independent rational bound floor')
  elif k.startswith(('check_sqrt2','check_phi')):
   n=int(k.removeprefix('check_sqrt2') if k.startswith('check_sqrt2') else k.removeprefix('check_phi'));M=10**n
   # floor(phi*10^n)=floor((M+sqrt(5*M^2))/2), all operations exact.
   f=str(math.isqrt(2*M*M) if k.startswith('check_sqrt2') else (M+math.isqrt(5*M*M))//2)
   s=got.removeprefix('⟨').removesuffix('⟩').split(',');assert len(s)==5 and s[0]=='1' and s[-2:]==[f,f],(k,s[0]);num+=1;print(k,'PASS independent integer-root floor')
print(num,'returns verified')
