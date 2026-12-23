import json,copy, pathlib,sys
from checker import fields,offsets,document,make_program
P=pathlib.Path(__file__).parent
fs=json.load(open(P/'CERTIFICATES.json'))
px=json.load(open(P/'PRICE-FAMILIES.json'))
panel=[]
def add(f,vals,name,yes,kind):
 panel.append({'family':f['name'],'degree':f['degree'],'claimdegree':f['claimdegree'],'start':name,'expected':yes,'kind':kind,'values':vals})
for f in fs:
 vals=fields(f);ds,ps,qs=offsets(f)
 add(f,vals,'valid-'+f['name'],True,'valid')
 for j in range(1,26):
  a=vals.copy();a[ps]+=j
  add(f,a,'badP-'+f['name']+f'-{j:02}',False,'numerator')
 for i,idx in enumerate((ds,1,2,0)):
  a=vals.copy();a[idx]+=1
  add(f,a,'badfixed-'+f['name']+f'-{i}',False,('denominator','base0','base1','identity')[i])
 for j,t in enumerate(('tuple','case')):
  a=vals.copy();a[ps]=t
  add(f,a,'badtype-'+f['name']+f'-{j}',False,'type')
 add(f,vals+[0],'badlength-'+f['name'],False,'shape')
# Claimed normalized sum=1+lambda*(n)_10: first ten n=0...9 agree, n=10 differs.
f=fs[0];_,_,q=offsets(f)
for j in range(1,21):
 a=fields(f);a[q+20]=j
 add(f,a,f'latefalse-{j:02}',False,'latefalse')
# Degree and coefficient-width growth separate; padded pair encodes same integer exactly.
for f in px:
 for b in [0,4,12]:
  a=fields(f);_,p,q=offsets(f)
  for i in range(p,q):a[i]+=2**b-1
  add(f,a,f'price-d{f["degree"]}-b{b}',True,'price')
(P/'PANEL.json').write_text(json.dumps(panel,indent=1)+'\n')
# Fixed syntax each family once, so source checker available as inspectable JSON graphs.
for f in fs+px:
 g,cs,e=make_program(f)
 name=f'{f["name"]}-d{f["degree"]}-q{f["claimdegree"]}'
 p=P/f'checker-{name}.json'
 p.write_text(json.dumps(g,separators=(',',':'))+'\n')
print(len(panel),sum(not x['expected'] for x in panel),sum(x['expected'] for x in panel))
