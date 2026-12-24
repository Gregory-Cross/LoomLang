"""Bad evaluators: w.py MODE EVALUATOR args..."""
import os, subprocess, sys, time, signal
mode, exe, *a = sys.argv[1:]
raw = sys.stdin.buffer.read()
p = subprocess.run([exe, *a], input=raw, capture_output=True); out, err, code = p.stdout, p.stderr, p.returncode
def put(b): sys.stdout.buffer.write(b); sys.stdout.buffer.flush()
if mode == 'same': put(out); sys.exit(code)
if mode == 'crash': put(out[:len(out)//2]); os.kill(os.getpid(), signal.SIGSEGV)
if mode == 'crash-after': put(out); os.kill(os.getpid(), signal.SIGSEGV)
if mode == 'exit1': put(out); sys.exit(1)
if mode == 'hang-after': put(out); time.sleep(1000)
if mode == 'hang-closed': put(out); os.close(1); os.close(2); time.sleep(1000)
if mode == 'too-much': put(out)
if mode == 'too-much':
    while True: put(b'x'*65536)
if mode == 'one-more': put(out + b'\n'); sys.exit(code)
if mode == 'one-less': put(out[:-1]); sys.exit(code)
if mode == 'stderr': put(out); sys.stderr.write('w'); sys.exit(code)
if mode == 'stderr-late': # a grandchild writes later
    put(out)
    if os.fork(): os._exit(code)
    time.sleep(1); put(b'late'); os._exit(0)
if mode == 'grandchild': # parent ends, a grandchild holds the pipes for ever
    put(out)
    if os.fork(): os._exit(code)
    time.sleep(30); os._exit(0)
if mode == 'flip': b = bytearray(out); b[len(b)//2] ^= 1; put(bytes(b)); sys.exit(code)
if mode == 'silent': sys.exit(0)
