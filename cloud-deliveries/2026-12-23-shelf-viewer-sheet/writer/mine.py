"""own second comparison: mine.py TREE prints outcome kinds and one digest over all outcomes and bytes"""
import sys,json,hashlib,collections,glob,os
sys.dont_write_bytecode=True;r=sys.argv[1];sys.path[:0]=[r+'/compiler/m2/machine',r+'/compiler/m2'];import a1_emit as a
D=[]
for f in sorted(glob.glob(r+'/reference/ocaml/*-program-starts.json')): D+=[json.dumps(d,ensure_ascii=False,separators=(',',':')).encode()+b'\n' for d in json.load(open(f))]
D+=[open(f,'rb').read() for f in sorted(glob.glob(r+'/compiler/m2/editions/E*/**/*.json',recursive=True))]
base=list(D)
for i,b in enumerate(base[::3]):
    try:d=json.loads(b)
    except ValueError: continue
    if type(d) is not dict: continue
    for k in list(d):
        e=dict(d);del e[k];D.append(json.dumps(e).encode()+b'\n');e=dict(d);e[k]=7;D.append(json.dumps(e).encode()+b'\n')
c=collections.Counter();h=hashlib.sha256()
for b in D:
    for o in('ordinary','linked-exact'):
        try: x=repr(a.prepare(b,o));k='ok'
        except Exception as e: k='refused';c[type(e).__name__]+=1;x=''
        c[k]+=1;h.update((k+x).encode())
        try: x=repr(a.emit(b,"production")) if o=='ordinary' else ''
        except TypeError as e: x='T'
        except Exception as e: x=type(e).__name__
        h.update(x.encode())
print(os.path.basename(r),len(D),dict(c),h.hexdigest()[:16])
