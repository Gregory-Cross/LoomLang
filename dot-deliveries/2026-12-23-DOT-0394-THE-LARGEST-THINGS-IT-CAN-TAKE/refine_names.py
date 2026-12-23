from run import *
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
lo,hi=65536,262144
for _ in range(8):
 n=(lo+hi)//2
 z=trial('names',n);emit(z)
 if z['status']=='match':lo=n
 else:hi=n
emit({'family':'names','summary':True,'last_success':lo,'first_failure':hi,'adjacent':hi-lo==1,'refinement':'ordinary name stack bracket'})
