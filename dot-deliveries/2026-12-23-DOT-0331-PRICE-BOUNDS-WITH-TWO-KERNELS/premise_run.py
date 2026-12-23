import pathlib,sys,fcntl,json
from native_run import capture
from campaign import invalid_controls,pairing
from guard_io import compact,sha
exe=pathlib.Path(sys.argv[1]).resolve();assert sha(exe.read_bytes())=="c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad"
for name,d in list(invalid_controls())+[("pair-"+str(n),pairing(n)) for n in (14,26)]:
 d=json.loads(compact(d));raw=compact(d)
 with open(sys.argv[2],"a+b") as lk:
  fcntl.flock(lk,fcntl.LOCK_EX);z=capture(exe,raw,d);fcntl.flock(lk,fcntl.LOCK_UN)
 z["case"]=name;z["input_sha"]=sha(raw);z["document"]=d
 # JSON booleans in native diagnostic are permitted data, not certificate fields.
 print(json.dumps(z,sort_keys=True,separators=(",",":"),ensure_ascii=False),flush=True)
