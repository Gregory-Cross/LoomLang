exec(open(__file__.replace('base-prices.py','formulas.py')).read().split('for x in range(256):')[0],globals())
for row in ('call.ordinary','literal.read','local.read','top.entry'):
 check(row,tuple(ev(z,{}) for z in base['rows'][row]['price']),(1,0),{})
for j in range(0,257):
 for i in (0,1,max(0,j-1),j,j+1,2**128):
  e={'i':i,'t':('tuple',),'v':i,'j':j,'s':j*bits(i)}
  for row,w in [('get.inside' if i<j else 'get.outside',(2+bits(i),0)),('length.tuple',(1+bits(j),bits(j))),('tuple.form',(e['s']+j+1,j+1)),('case.form',(bits(i)+2,2))]:
   check(row,tuple(ev(z,e) for z in base['rows'][row]['price']),w,e)
  for row,v,w in [('get.wrong-kind',e|{'t':i,'i':('case',)},(bits(i)+2,0)),('length.wrong-kind',e|{'t':i},(bits(i)+1,0))]:
   check(row,tuple(ev(z,v) for z in base['rows'][row]['price']),w,v)
  for row in ('add.wrong-kind','sub.wrong-kind','compare.wrong-kind'):
   check(row,tuple(ev(z,{'x':i,'y':('tuple',)}) for z in base['rows'][row]['price']),(bits(i)+2,0),e)
# D formula and symbolic numeric endpoints: samples with small and huge widths, no interval enumeration.
for _ in range(10000):
 a=rng.randrange(1,257);b=rng.randrange(1,257);e=env(1<<(a-1),1<<(b-1));C=rng.randrange(0,1<<min(b,20))
 for row in d['widths']['S']:
  if row=='divmod.funded' and a<b:continue
  e['R']=a+4
  kind,*s=wordS(row,e)
  for end in s:check(row+'.D-image',ev(d['widths']['image'],{'s':end,'C':C}),max(0,end-C),e)
out={'counts':dict(cnt),'total':sum(cnt.values()),'differences_first100':diff}
(p/'BASE-PRICES.json').write_text(json.dumps(out,indent=2)+'\n');print(out['total'],len(diff))
