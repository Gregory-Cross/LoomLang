import run,generate,resource
old=run.make
def make(f,n):
 d,_,w,v=old('nesting',n);d['start']=f+'-'+str(n);d['grant']['W']=0
 return d,generate.canonical(d),[0,0],'work-stop'
run.make=make
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
for n in [16384,65536]:
 z=run.trial('nest-admit',n);run.emit(z)
 if z['status']!='match':break
