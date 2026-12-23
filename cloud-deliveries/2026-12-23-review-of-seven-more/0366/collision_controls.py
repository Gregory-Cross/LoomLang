"""What the author's six extra controls add to the fault table. usage: collision_controls.py AUTHOR_FOLDER VARIANTS_FOLDER"""
import sys,types,io,contextlib
A=sys.argv[1:3]; sys.argv=['faults.py',A[0],'-','1']
with contextlib.redirect_stdout(io.StringIO()):
    from faults import *
ix=json.load(open(A[0]+'/ARCHIVE-INDEX.json'))['collision_records']; b=lzma.decompress(base64.b64decode(b''.join(open(A[0]+'/'+c,'rb').read().strip() for c in ix['chunks']))); i=0
while i<len(b):
    j=b.index(b'\n',i); h=json.loads(b[i:j]); i=j+1; p=[]
    for k in('input','stdout','stderr'): p.append(b[i:i+h[k+'_bytes']]); i+=h[k+'_bytes']
    hit=[k[:3] for k,(x,y) in (readers(p[1],rows(p[1]),None) if p[1] else {}).items() if x!=y]
    ref=run_raw(p[0],'ordinary')[:2]; hit+=[v for v in sorted(os.listdir(A[1])) if run_raw(p[0],'ordinary',exe=f'{A[1]}/{v}/evaluator')[:2]!=ref]
    print(h['id'],hit)
