"""Execute a bounded command and record children peak RSS and elapsed time."""
import json, resource, subprocess, sys, time
from pathlib import Path
log=Path(sys.argv[1]); timeout_s=int(sys.argv[2]); cmd=sys.argv[3:]
t=time.monotonic()
try:
    rc=subprocess.run(cmd, timeout=timeout_s).returncode
    timed_out=False
except subprocess.TimeoutExpired:
    rc=124
    timed_out=True
log.write_text(json.dumps(dict(command=cmd,elapsed_seconds=time.monotonic()-t,
    peak_child_RSS_KiB=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
    exit=rc,timed_out=timed_out,RLIMIT_AS_bytes=resource.getrlimit(resource.RLIMIT_AS)[0]))+"\n")
sys.exit(rc)
