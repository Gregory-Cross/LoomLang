"""deliver.py: patches of the one list from the commits of `final`, plan.json with every state of every file, for every choice of letters."""
import hashlib,itertools,json,os,re,shutil,subprocess,sys,tempfile
S=os.environ['S']; G=S+'/lf'; D=os.environ['REPO']+'/cloud-deliveries/2026-12-24-one-list'; TR=S+'/in/third-reader'
sys.argv=['x']; IX=tempfile.mkdtemp()+'/i'
def git(*a,index=None,given=None,may=False,cwd=G):
    p=subprocess.run(['git','-c','core.whitespace=-trailing-space,-blank-at-eof','-c','apply.whitespace=nowarn',*a],cwd=cwd,input=given,capture_output=True,env={**os.environ,**({'GIT_INDEX_FILE':index} if index else {})})
    if p.returncode:
        if may: return None
        sys.exit(f'{a[:3]}: {p.stderr.decode()[-900:]}')
    return p.stdout
sha=lambda b:hashlib.sha256(b).hexdigest()
old=json.load(open(TR+'/plan.json'))
for d in('series','owner'): shutil.rmtree(D+'/'+d,ignore_errors=True); os.makedirs(D+'/'+d)
log=[l.split(' ',1) for l in git('log','--reverse','--format=%H %s','final').decode().splitlines()]; at={s:h for h,s in log}; order=[h for h,_ in log]
def diff(a,b): return git('diff','-U1','--binary','--full-index','--no-renames',a,b)
def write(d,name,patch,msg): open(f'{D}/{d}/{name}.patch','wb').write(patch); msg is None or open(f'{D}/{d}/{name}.msg','wb').write(msg)
note=[]
subj={r['patch']:r for r in old['series']+old['owner']}
for r in old['series']:       # those that came out as delivered stay byte for byte
    n=r['patch']; s=next((x for x in at if x.split()[0]==n or x==n or git('log','-1','--format=%B',at[x]).strip()==open(f"{TR}/series/{n}.msg",'rb').read().strip()),None); h=at[s]; raw=open(f'{TR}/series/{n}.patch','rb').read()
    pre=dict(re.findall(rb'^diff --git a/.* b/(.*)\n(?:.*mode.*\n)*index (\w{40})\.\.',raw,re.M)); have={f:git('rev-parse',f'{h}^:{f.decode()}',may=True) for f in pre}
    if any((have[f] or b'0'*40).strip()!=pre[f] for f in pre): raw=diff(h+'^',h); note.append(n)
    write('series',n,raw,open(f'{TR}/series/{n}.msg','rb').read())
print('fitted to the last form:',note)
A=S+'/in/for-visitors/'; M=lambda p:open(p,'rb').read()
def new(d,name,msg,first=None): d0=at[name+' AS DELIVERED']; h=at.get(name+' MENDS',d0); write(d,name,diff(d0+'^',h),msg)
new('series','21-roughly-how-many',M(A+'series/21-roughly-how-many.msg'))
new('series','22-more-compilers',b"Compile on Linux with gcc or clang, and say when nobody tried the compiler\n\nA block written in parts goes on; a compiler that makes no program, or stands at a\nrelative path, is met in plain words. SAME speaks of one start and one compiler.\n")
new('series','23-names',b"Prove in Lean that a program with other names returns the same at the same price\n\nFor editions 3 and 4: names of definitions, sites and choices, the order of\ndefinitions, and definitions added. The lists of fingerprints have the new theorems.\n")
for r in old['owner']:
    write('owner',r['patch'],M(f"{TR}/owner/{r['patch']}.patch"),M(f"{TR}/owner/{r['message']}.msg"))
for n in('p-negative-numbers','q-euclid-exercise','r-two-price-sentences','s-allowance-of-21','t-one-comparison-less'): new('owner',n,M(A+f'owner/{n}.msg'))
new('owner','u-which-compiler',b"Say on the page which compilers were tried, and with how many starts\n")
vm=b"Show on the page how a proof is carried over to a program with other names\n"; new('owner','v-carry-over.with-q',vm) if 'v-carry-over.with-q AS DELIVERED' in at else write('owner','v-carry-over.with-q',diff(at['v-carry-over AS DELIVERED']+'^',at['v-carry-over MENDS']),vm)
# v without q: the delivered patch, and the same mends
t=S+'/voq'; shutil.rmtree(t,ignore_errors=True); git('worktree','prune'); git('worktree','add','-f','--detach',t,at['p-negative-numbers MENDS']); subprocess.run(['git','apply','--index',S+'/in/script-and-names/patches/4-owner-prove-page.patch'],cwd=t,check=True)
git('apply','--index','-',given=diff(at['v-carry-over AS DELIVERED'],at['v-carry-over MENDS']),cwd=t); write('owner','v-carry-over.without-q',git('diff','-U1','--cached','--binary','--full-index','--no-renames',cwd=t),vm); git('worktree','remove','--force',t)
LET={**old['letters'],'p':'negative numbers','q':'an exercise in proving','r':'two sentences on prices','s':'an allowance for program 21','t':'one comparison less','u':'which compiler','v':'a proof carried over'}
NEEDS={**old['needs'],'p':'a','q':'i','s':'k','t':'b','u':'g','v':'i'}
def row(d,p,w='',wo=''): return {'patch':p,'message':p,'with':w,'without':wo,'sha256':sha(M(f'{D}/{d}/{p}.patch')),'message_sha256':sha(M(f'{D}/{d}/{p}.msg'))}
R=[row('owner',r['patch'],r['with'],r['without']) for r in old['owner']]+[row('owner',n,n[0]) for n in('p-negative-numbers','q-euclid-exercise','r-two-price-sentences','s-allowance-of-21','t-one-comparison-less','u-which-compiler')]+[row('owner','v-carry-over.with-q','vq'),row('owner','v-carry-over.without-q','v','q')]
B=json.load(open(S+'/tr-lf/plan.json')); plan={'main':old['main'],'before':B['before'],'freeze':B['freeze'],'letters':LET,'needs':NEEDS}
git('read-tree',at[next(s for s in at if s.startswith('STAND-IN'))],index=IX); ser=[row('series',f[:-6]) for f in sorted(os.listdir(D+'/series')) if f.endswith('.patch')]
for r in ser: git('apply','--cached','-',index=IX,given=M(f"{D}/series/{r['patch']}.patch")); r['tree']=git('write-tree',index=IX).decode().strip()
base=ser[-1]['tree']; plan['series']=ser; plan['owner']=R
listing=lambda t:{x.split('\t',1)[1]:x.split('\t')[0] for x in git('ls-tree','-r','-z',t).decode().split('\0') if x}; first=listing(base)
files={r['patch']:[f.decode() for f in re.findall(rb'^diff --git a/.* b/(.*)$',M(f"{D}/owner/{r['patch']}.patch"),re.M)] for r in R}
# file by file: a patch does the same to a file whatever the others are, so cut each patch into its files
part={}
for r in R:
    for c in re.split(rb'(?m)^(?=diff --git )',M(f"{D}/owner/{r['patch']}.patch"))[1:]: part[r['patch'],re.match(rb'diff --git a/.* b/(.*)\n',c)[1].decode()]=c
memo={}
def put(f,state,p):
    if (f,state,p) not in memo:
        git('read-tree','--empty',index=IX)
        if state: git('update-index','--index-info',index=IX,given=f'{state.split()[0]} {state.split()[2]}\t{f}\n'.encode())
        if git('apply','--cached','-',index=IX,given=part[p,f],may=True) is None: memo[f,state,p]='FAILS'
        else: o=git('ls-files','-s',index=IX).decode().split(); memo[f,state,p]=f'{o[0]} blob {o[1]}' if o else None
    return memo[f,state,p]
plan['files']={}; total=0; bad=set()
for f in sorted({f for v in files.values() for f in v}):
    rows=[r for r in R if f in files[r['patch']]]; L=set(''.join(r['with']+r['without'] for r in rows))
    while (m:=L|{y for x in L for y in NEEDS.get(x,'')})!=L: L=m
    L=sorted(L); st={}
    for n in range(len(L)+1):
        for c in itertools.combinations(L,n):
            if not all(set(NEEDS.get(x,''))<=set(c) for x in c): continue
            s=first.get(f)
            for r in rows:
                if set(r['with'])<=set(c) and not set(r['without'])&set(c):
                    s=put(f,s,r['patch'])
                    if s=='FAILS': bad.add((f,''.join(c),r['patch'])); break
            st[''.join(c)]=s.split()[2] if s and s!='FAILS' else s
    total+=len(st); plan['files'][f]={'letters':''.join(L),'is':st,'before':first[f].split()[2] if f in first else None}
print('files',len(plan['files']),'states tried',total,'applications',len(memo),'FAILS',len(bad),sorted(bad,key=lambda b:len(b[1])))
def choices():
    L=sorted(LET); n=0
    for m in range(1<<len(L)):
        c={L[i] for i in range(len(L)) if m>>i&1}; n+=all(set(NEEDS.get(x,''))<=c for x in c)
    return n
plan['choices']=choices(); print('choices allowed',plan['choices'])
git('read-tree',base,index=IX)
for r in R:
    if set(r['with'])<=set(LET) and not r['without']: git('apply','--cached','-',index=IX,given=M(f"{D}/owner/{r['patch']}.patch")); r['tree']=git('write-tree',index=IX).decode().strip()
print('all yes',r0:=[r for r in R if 'tree' in r][-1]['tree'],r0==git('rev-parse','final^{tree}').decode().strip())
json.dump(plan,open(D+'/plan.json','w',newline='\n'),indent=0,ensure_ascii=False)
for d in('series','owner'): open(f'{D}/{d}/SHA256SUMS','w',newline='\n').write(''.join(f'{sha(M(f"{D}/{d}/{f}"))}  {f}\n' for f in sorted(os.listdir(f'{D}/{d}')) if f!='SHA256SUMS'))
