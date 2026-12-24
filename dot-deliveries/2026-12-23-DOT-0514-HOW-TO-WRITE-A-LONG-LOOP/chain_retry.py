from replay import *
with open(Q.parent/'loom-workshop-r5/build.lock','a') as lock:
 for n in (10,40,100):
  j,expect=build(n,5,True)
  fcntl.flock(lock,fcntl.LOCK_EX)
  try:r=run(j,expect)
  finally:fcntl.flock(lock,fcntl.LOCK_UN)
  print(json.dumps(dict(size=n,rule=5,after=True,**r)))
