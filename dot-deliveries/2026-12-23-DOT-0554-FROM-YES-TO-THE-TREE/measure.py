"""Linux subprocess resource/elapsed measurement including child CPU."""
import subprocess,time,resource,sys
a=time.monotonic();p=subprocess.run(sys.argv[1:])
b=resource.getrusage(resource.RUSAGE_CHILDREN)
print(f'elapsed={time.monotonic()-a:.3f}s peakRSS_KiB={b.ru_maxrss} exit={p.returncode}',flush=True)
sys.exit(p.returncode)
