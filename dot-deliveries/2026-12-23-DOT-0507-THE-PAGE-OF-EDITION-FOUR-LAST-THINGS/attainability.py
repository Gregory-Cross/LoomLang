exec(open(__file__.replace('attainability.py','formulas.py')).read().split('for x in range(256):')[0],globals())
seen=collections.defaultdict(set);bad=[]
for x in range(256):
 for y in range(256):
  e=env(x,y);a=e['a'];b=e['b'];e['R']=a+4
  for row in d['widths']['S']:
   if row=='divmod.funded' and (y==0 or a<b):continue
   op=row.split('.')[0]
   c={'add':lambda:bits(x+y),'sub':lambda:bits(max(0,x-y)),'mul':lambda:bits(x*y),'divmod':lambda:3+bits(x//y)+bits(x%y),'shl':lambda:a+y if x else 1,'shr':lambda:max(1,a-y),'and':lambda:bits(x&y),'or':lambda:bits(x|y),'xor':lambda:bits(x^y)}[op]()
   seen[row,a,b].add(c)
for (row,a,b),actual in seen.items():
 e={'a':a,'b':b,'m':max(a,b),'u':(1<<b)-1,'l':0 if b==1 else 1<<(b-1),'R':a+4}
 kind,*s=wordS(row,e);expected=set(s) if kind=='set' else set(range(s[-2],s[-1]+1))
 if kind=='point-interval':expected.add(s[0])
 if not actual<=expected or (actual!=expected and not(row=='divmod.funded' and b>=2)):
  bad.append({'row':row,'a':a,'b':b,'not_included':sorted(actual-expected),'missing':sorted(expected-actual)})
(p/'ATTAINABILITY.json').write_text(json.dumps({'contexts':len(seen),'unexpected':bad},indent=2)+'\n')
print(len(seen),len(bad))
