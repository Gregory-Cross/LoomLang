import json,hashlib,subprocess,sys
D,e=sys.argv[1:]; n=0; X=json.load(open(D+"/EXPECTED.json"))
for x in X:
    raw=open(f"{D}/starts/{x['start']}.json","rb").read(); assert hashlib.sha256(raw).hexdigest()==x["input_sha256"]
    o=subprocess.run([e,json.loads(raw)["batch"]+"/"+x["start"],x["observer"],"program-stdin",str(len(raw))],input=raw,capture_output=True).stdout
    n+=hashlib.sha256(o).hexdigest()==x["stdout_sha256"]
print(n,"of",len(X),"raw records have the author's SHA-256")
