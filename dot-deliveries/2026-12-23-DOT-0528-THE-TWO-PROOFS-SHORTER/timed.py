import os,sys,time,resource,subprocess
resource.setrlimit(resource.RLIMIT_AS,(8*1024**3,8*1024**3))
t=time.monotonic()
try:r=subprocess.run(sys.argv[1:],timeout=120);rc=r.returncode
except subprocess.TimeoutExpired:rc=124
print('elapsed %.3f peak-child-KiB %s exit %d'%(time.monotonic()-t,resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,rc),flush=True)
raise SystemExit(rc)
