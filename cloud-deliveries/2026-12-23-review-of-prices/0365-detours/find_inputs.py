"""usage: find_inputs.py SRC SRC365 REPO. Hash every file bound by 0365 against the unpacked public branches; pinned files from REPO."""
import json,sys,subprocess,hashlib,collections as C,glob,os
S,X,R=sys.argv[1:4];D=glob.glob(S+'/0365*/dot-deliveries/2026*')[0]
rows=[r for i in '012' for r in json.load(open(f'{D}/INPUT-BINDINGS-0{i}.json'))]
roots=glob.glob(X+'/*');res=C.Counter();bad=[]
def git(*a):return subprocess.run(['git','-C',R,*a],capture_output=True)
for r in rows:
    k=(r['commit'][:12],r['path'].split('/')[1]);st='absent'
    for q in roots:
        p=q+'/'+r['path']
        if os.path.isfile(p):
            b=open(p,'rb').read();st='equal' if hashlib.sha256(b).hexdigest()==r['sha256'] and len(b)==r['bytes'] else 'DIFFERENT'
            if st=='equal':break
    if st=='absent':
        z=git('show',r['commit']+':'+r['path'])
        if z.returncode==0:st='equal' if hashlib.sha256(z.stdout).hexdigest()==r['sha256'] else 'DIFFERENT'
    res[k+(st,)]+=1
    if st=='DIFFERENT':bad.append(r['path'])
for k,v in sorted(res.items()):print(*k,v,'commit present' if git('cat-file','-e',k[0]).returncode==0 else 'commit absent')
print('total',len(rows),bad)
