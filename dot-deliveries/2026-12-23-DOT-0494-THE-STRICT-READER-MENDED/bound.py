from panel import *
import reader,resource
resource.setrlimit(resource.RLIMIT_AS,(4194304*1024,4194304*1024))
for n in (99999,100000):
 x=copy.deepcopy(base);x['pool']['wide']=['tuple',['two']*n];x['admissions']['h']='wide'
 print(n+1,reader.classify(dump(x)))
x=copy.deepcopy(base)
for i in range(2000):x['pool']['p'+str(i)]=['tuple',['two' if i==0 else 'p'+str(i-1)]]
x['admissions']['h']='p1999'
print('pool depth 2000',reader.classify(dump(x)))
