from panel import *
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
for t,i,n,v in draw():
 for k in ('and','or','xor'):
  d=build(t,set(OPS)-{k},n,True);m=Model(d)
  try:z=m.run(v);status='match' if z==oracle(t,n,v) else 'difference'
  except Cut:status='model-cap'
  print(json.dumps({'task':t,'i':i,'n':n,'operation':k,'status':status,'W':m.W,'C':m.C,'E':m.E},separators=(',',':')),flush=True)
