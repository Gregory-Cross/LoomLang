# Same fixed panel; formula interpreter from the explicit prefix, no test execution on import.
exec(open(__file__.replace('ranges.py','formulas.py')).read().split('for x in range(256):')[0],globals())
def wordranges(row,e):
 a,b,x,y=e['a'],e['b'],e['x'],e['y'];m=max(a,b)
 r=lambda pos,start,end,s:(pos,start,end,s)
 cols=[r(1,0,a-1,'column'),r(2,0,b-1,'column')]
 if row in ('add.natural','sub.natural'):return cols,cols
 if row=='mul.natural':
  c=bits(x*y);return cols,[r(1,0,min(a,c)-1,'column'),r(2,0,min(b,c)-1,'column')]
 if row=='divmod.funded':
  z=[r(1,a-1,0,'dividend'),r(2,b-1,0,'compare')]
  if x//y:z.append(r(2,0,b-1,'subtract'))
  return z,z
 if row=='divmod.short':return None,[r(1,a-1,0,'remainder-emission')]
 if row=='shl.natural':
  z=[r(2,b-1,0,'amount')]
  if a==1:z.append(r(1,0,0,'zero-test'))
  return z,[r(1,0,a-1,'copy')] if x else []
 if row=='shr.natural':return ([r(2,b-1,0,'amount')] if b<=bits(a) else None),([r(1,y,a-1,'copy')] if y<a else [])
 if row=='compare.same-width':
  f=max(0,(x^y).bit_length()-1);return None,[r(1,a-1,f,'compare'),r(2,a-1,f,'compare')]
 if row=='compare.different-width':return None,[]
 op=row.split('.')[0];c=bits({'and':x&y,'or':x|y,'xor':x^y}[op]);t=min(a,b) if op=='and' else m
 return [r(i,min(t,z)-1,c-1,'column') for i,z in ((1,a),(2,b)) if min(t,z)>=c],[r(i,0,min(c,z)-1,'column') for i,z in ((1,a),(2,b))]
def runtest(x,y):
 e=env(x,y)
 rows=['add.natural','sub.natural','mul.natural','shl.natural','shr.natural','and.natural','or.natural','xor.natural','compare.same-width' if e['a']==e['b'] else 'compare.different-width']
 if y:rows.append('divmod.short' if e['a']<e['b'] else 'divmod.funded')
 for row in rows:
  v=e.copy();op=row.split('.')[0];v['t']=min(e['a'],e['b']) if op=='and' else e['m'];v['f']=max(0,(x^y).bit_length()-1);v['c']=bits({'and':x&y,'or':x|y,'xor':x^y,'mul':x*y}.get(op,0))
  w=wordranges(row,v)
  for j,k in enumerate(('size','stage')):
   rs=d['digit_ranges'][row][k]
   z=None if rs is None else [(r['position'],ev(r['first'],v),ev(r['last'],v),r['sweep']) for r in rs if 'if' not in r or ev(r['if'],v)]
   # Compare far shr as literal descriptor list vs words omission (empty vs absent); report as a specific representation distinction.
   if row=='shr.natural' and k=='size' and v['b']>bits(v['a']):
    check(row+'.far-size-raw',z,w[j],v);check(row+'.far-size-with-header-override',None if ev(d['rows'][row]['size_from_headers'],v) else z,w[j],v)
   else:check(row+'.'+k,z,w[j],v)
for x in range(256):
 for y in range(256):runtest(x,y)
for _ in range(1000):
 a,b=rng.randrange(9,257),rng.randrange(9,257);runtest((1<<(a-1))|rng.getrandbits(a-1),(1<<(b-1))|rng.getrandbits(b-1))
out={'counts':dict(cnt),'total':sum(cnt.values()),'differences_first100':diff,'difference_counts':dict(errors)}
(p/'RANGES.json').write_text(json.dumps(out,indent=2)+'\n');print(out['total'],len(diff))
