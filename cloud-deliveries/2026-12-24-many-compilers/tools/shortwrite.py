#!/usr/bin/env python3
"""python3 shortwrite.py PROGRAM OFFER [BYTES]: read BYTES of the record, let the program wait in a write to the full pipe, stop and continue it
as Ctrl-Z and fg do, then read the rest. Prints exit, bytes and standard error."""
import os, signal, subprocess, sys, time
f = os.open("/dev/null", os.O_WRONLY); first = int(sys.argv[3]) if len(sys.argv) > 3 else 80_000_000
p = subprocess.Popen([sys.argv[1]], stdin=open(sys.argv[2], "rb"), stdout=subprocess.PIPE, stderr=subprocess.PIPE, env={"LOOM_M1_READY": str(f)}, pass_fds=(f,))
n = 0
while n < first: n += len(os.read(p.stdout.fileno(), first - n))
time.sleep(.3); os.kill(p.pid, signal.SIGSTOP); time.sleep(.2); os.kill(p.pid, signal.SIGCONT); time.sleep(.2)
while b := os.read(p.stdout.fileno(), 1 << 20): n += len(b)
print("exit", p.wait(), n, "bytes", p.stderr.read().decode()[:200].strip())
