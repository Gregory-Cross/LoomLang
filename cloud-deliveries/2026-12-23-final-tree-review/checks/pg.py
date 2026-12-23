import json,sys
sys.set_int_max_str_digits(0); sys.path.insert(0,sys.argv[1]+"/compiler/m2/machine"); import a1_bundle,a1_emit,hashlib
h=hashlib.sha256(); n=0
for l in open(sys.argv[1]+"/compiler/m2/editions/E4/tests/starts.jsonl"):
    d=json.loads(l)
    try: u,m=a1_bundle.bundle(a1_emit.written(d),"production",None,0)
    except ValueError: continue
    n+=1; h.update(repr(sorted(u.items())).encode())
print(n,h.hexdigest()[:16],m.get("descriptor"))
