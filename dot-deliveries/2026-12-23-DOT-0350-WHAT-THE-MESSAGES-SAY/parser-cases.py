import sys,pathlib,json,fcntl,subprocess,resource,hashlib,base64
q=pathlib.Path(sys.argv[1]);exe=sys.argv[2];lock=sys.argv[3]
assert hashlib.sha256(pathlib.Path(exe).read_bytes()).hexdigest()=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
cases={'empty':b'','open-object':b'{','colon':b'{"x" 1}','object-separator':b'{"x":1 "y":2}','array-separator':b'[1 2]','duplicate':b'{"x":0,"x":0}','utf8':b'"\xff"','escape':b'"\\n"','control':b'"\n"','unterminated':b'"','null':b'nulx','trailing':b'0x','zero':b'01','boolean':b'true','depth':b'['*65+b'0'+b']'*65,'root-array':b'[]','root-empty-object':b'{}'}
def cap():
 resource.setrlimit(resource.RLIMIT_AS,(1024**3,1024**3));resource.setrlimit(resource.RLIMIT_FSIZE,(8_000_000,8_000_000))
with open(lock,'r') as f:
 fcntl.flock(f,fcntl.LOCK_EX)
 for k,b in cases.items():
  r=subprocess.run([exe,'E3/control','ordinary','program-stdin',str(len(b))],input=b,capture_output=True,timeout=5,preexec_fn=cap)
  print(json.dumps(dict(case=k,bytes=len(b),base64=base64.b64encode(b).decode(),exit=r.returncode,stderr=r.stderr.decode('utf8','backslashreplace'),stdout=r.stdout.decode('utf8','backslashreplace'))))
 fcntl.flock(f,fcntl.LOCK_UN)
