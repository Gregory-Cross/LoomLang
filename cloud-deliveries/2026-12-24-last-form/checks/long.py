import hashlib,json,subprocess,sys
ev,*fs=sys.argv[1:]
for f in fs:
    d=json.load(open(f)); raw=(json.dumps(d,sort_keys=True,separators=(",",":"),ensure_ascii=False)+"\n").encode()
    for o in ("ordinary","linked-exact"):
        p=subprocess.Popen([ev,d["batch"]+"/"+d["start"],o,"program-stdin",str(len(raw))],stdin=subprocess.PIPE,stdout=subprocess.PIPE); p.stdin.write(raw); p.stdin.close(); h=hashlib.sha256(); n=0
        while b:=p.stdout.read(1<<20): h.update(b); n+=len(b)
        print(d["start"],o,p.wait(),n,h.hexdigest()[:16],flush=True)
