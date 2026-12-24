"""faults.py NAME...: one fault each in a copy of w3 with w1's compiled proofs, in the new lines only; then the checks that are due to notice it. Healthy ones first (NAME h1..h3)."""
import os,sys,shutil,subprocess,time
S=os.environ['S']; W='reference/lean/'; Pr=W+'E4-shelf/Shelf4/Signed/Proved.lean'; Al=W+'E4-shelf/Shelf4/Colours/Allowance.lean'; Rn=W+'E3/LoomE3/Renamed.lean'
shelf4=[('E4-shelf','lake build Shelf4 LoomE4.Decode Shelf.Pell.ShelfAudit Shelf4.Network.Pins'),('E4-shelf','python3 -B ../E3/checks/fingerprints.py'),('E4-shelf','lake env lean checks/Audit.lean')]
names3=[('E3','lake build LoomE3'),('E3','python3 -B checks/fingerprints.py'),('E3','lake env lean checks/Audit.lean'),('E3-shelf','lake build Shelf Shelf.First Shelf.Planar.Proved'),('E3-shelf','lake env lean checks/Carried.lean')]
top=lambda c:('../..',c); sg=top('python3 docs/start/signed_check.py 60'); pp=top('python3 docs/start/prove/check_page.py'); lc=top('PATH='+S+'/shim:$PATH python3 compiler/linux_compile_test.py '+S+'/loom-linux/evaluator')
F={'h1':([],[*shelf4,sg]),'h2':([],names3),'h3':([],[pp,lc]),
 'A1 (-a)(-b) comes out negative, in the file':([('docs/start/signed.json','"s18": ["call", "fromNat", ["s19"]], "s19": ["prim", "mul"','"s18": ["call", "negative", ["s19"]], "s19": ["prim", "mul"')],[sg,shelf4[0],shelf4[2]]),
 'A2 the ten must stand right behind main, unseen in the statements':([(Pr,'some d → P.defs[at_ i]? = some d','some d → P.defs[at_ i]? = some d ∧ at_ i = i + 1'),*[(Pr,f'(h {i} _ rfl) rfl',f'(h {i} _ rfl).1 rfl') for i in range(8)],(Pr,'h 8 _ rfl) rfl, body_compare]\n  unfold','h 8 _ rfl).1 rfl, body_compare]\n  unfold'),(Pr,'h 8 _ rfl) rfl, body_compare]; rfl','h 8 _ rfl).1 rfl, body_compare]; rfl'),(Pr,'(h 9 _ rfl) rfl','(h 9 _ rfl).1 rfl'),(W+'E4-shelf/Shelf4/Signed/Example.lean','fun i d h => by simpa [program] using h','fun i d h => ⟨by simpa [program] using h, rfl⟩')],shelf4),
 'A3 a stop with enough shows wrong evidence only above one point':([(Al,'theorem otherwise_wrong {n k : Nat}','theorem otherwise_wrong {n k : Nat} (_ : 1 < n)')],shelf4),
 'A4 the solution forgets that g divides b':([('docs/start/prove/solutions/EuclidProof.lean','∃ g, v = .nat g ∧ g ∣ a ∧ g ∣ b ∧ ∀','∃ g, v = .nat g ∧ g ∣ a ∧ ∀'),('docs/start/prove/solutions/EuclidProof.lean','Nat.gcd_dvd_left a b, Nat.gcd_dvd_right a b,','Nat.gcd_dvd_left a b,')],[pp]),
 'B1 Alike asks for as many definitions as before':([(Rn,'  Q.entry = (r.between P Q).place P.entry ∧\n  P.defs','  Q.entry = (r.between P Q).place P.entry ∧ (P.defs.length = Q.defs.length ∧ True) ∧\n  P.defs'),(Rn,'congrArg (·[f]?) h.2','congrArg (·[f]?) h.2.2')],names3),
 'B2 run_before says nothing of the price':([(Rn,"theorem run_before {place : Nat → Nat} (h : Alike { place } P Q) {σ x k o v} (run : Runs Q σ x k o) (ret : o.result = .returned v) :\n    ∃ o', Runs P none x k o' ∧ o'.result = .returned v ∧ total o'.trace = total o.trace := by","theorem run_before {place : Nat → Nat} (h : Alike { place } P Q) {σ x k o v} (run : Runs Q σ x k o) (ret : o.result = .returned v) :\n    ∃ o', Runs P none x k o' ∧ o'.result = .returned v ∧ total o'.trace = total o'.trace := by"),(Rn,"  exact ⟨o', by rwa [same]⟩","  exact ⟨o', by rw [same]; exact ⟨h'.1, h'.2.1, rfl⟩⟩")],names3),
 'B3 SAME though a program wrote to standard error':([('compiler/linux-compile.py',' and not (a.said or b.said) else "BROKEN OFF"',' else "BROKEN OFF"')],[lc]),
 'B4 prepare.py compares the file with itself':([('docs/start/prove/prepare.py','(@repr _ LoomE3.instReprProgram SPACE.program).pretty','(@repr _ LoomE3.instReprProgram p).pretty')],[pp])}
for n in sys.argv[1:]:
    name=next(k for k in F if k.split()[0]==n); plants,checks=F[name]; T=f'{S}/f/{n}/LoomLang'; os.makedirs(S+'/f/'+n,exist_ok=True); shutil.rmtree(T,ignore_errors=True); shutil.copytree(S+'/w3',T,ignore=shutil.ignore_patterns('.git','.check'))
    if any(c[0].startswith('E') for c in checks):
        for d in('E3','E3-shelf','E4','E4-shelf'): shutil.copytree(f'{S}/w1/{W}{d}/.lake',f'{T}/{W}{d}/.lake',dirs_exist_ok=True)
    if not os.path.exists(f'{S}/f/{n}/loom-linux'): shutil.copytree(S+'/loom-linux',f'{S}/f/{n}/loom-linux')
    for f,a,b in plants:
        t=open(T+'/'+f,encoding='utf-8').read(); assert t.count(a)==1,(n,f,t.count(a),a); open(T+'/'+f,'w',encoding='utf-8').write(t.replace(a,b))
    for d,c in checks:
        t=time.time(); p=subprocess.run(c.replace(S+'/loom-linux',f'{S}/f/{n}/loom-linux'),shell=True,cwd=f'{T}/{W}{d}' if d[0]=='E' else T,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,env={**os.environ,'LEAN_NUM_THREADS':'1'})
        tail=[l for l in p.stdout.splitlines() if l.strip() and not l.startswith(('⚠','✔'))]; key=[l for l in tail if 'error' in l or 'FAIL' in l or 'moved' in l or 'not ' in l or 'other' in l][:2] or tail[-1:]
        print(f'{name} | {c.split("/")[-1][:40]} | '+('passes' if not p.returncode else 'NOTICED')+f' | {time.time()-t:.0f} s | '+' // '.join(key)[:260],flush=True)
    shutil.rmtree(T)
