"""Packages B and C: definitions bent and theorems weakened, with every proof mended so that the folder still builds. `delivered`: B's own statement
file, axiom audit, word list and program comparison (its byte pins left out). `mended`: the check of my package. C came without a check."""
import subprocess,sys,shutil,pathlib,os,re,concurrent.futures as cf
S=pathlib.Path(sys.argv[1]); L=S/'L/bin'
ENV={**os.environ,'PATH':f'{L}:{os.environ["PATH"]}','LEAN_NUM_THREADS':'1'}
EXTRA=lambda t,first:t.replace('def program : Program :=','def programX : Program :=')
def swap(w,part,ns):          # the proofs speak of a program with one definition more; one like the file stands beside it for the comparison
    f=w/f'Shelf4/{part}/Program.lean'; t=f.read_text()
    line=re.search(r'^def program : Program := .*$',t,re.M)[0]
    t=re.sub(r'\bprogram\b','programX',t).replace('def programX : Program := ','def programX : Program := ',1)
    d=re.findall(r'«definition_\w+»',line)[-1]; new=line.replace('def program :','def programX :').replace(d+']',d+', '+d+']')
    assert new!=line; t=t.replace(line.replace('def program :','def programX :'),new)
    put(f,t.rstrip()+'\n')
    t=f.read_text(); i=t.rindex('\nend ')+1; put(f,t[:i]+line+'\n'+t[i:])
    for g in (w/'Shelf4').rglob('*.lean'):
        if g!=f:
            u=g.read_text(); v=re.sub(r'(?<![\w.])'+ns+r'\.program\b',ns+'.programX',u)
            if u!=v: put(g,v)
def put(p,t):
    if p.exists(): p.unlink()
    p.write_text(t)
def aside(w,names,file,end):
    for g in (w/'Shelf4').rglob('*.lean'):
        t=u=g.read_text()
        for n in names: u=re.sub(r'(?<![\w])'+n+r'(?![\w])',n+'0',u)
        if g==w/file: u+=end
        if t!=u: put(g,u)
SKIP=lambda w,f: put(w/f,re.sub(r'((?:^import .*\n)+)',r'''\1import Lean.Elab.Command
@[command_elab Lean.Parser.Command.declaration] def LoomE4.skip : Lean.Elab.Command.CommandElab := fun s => do
  if s[1].isOfKind ``Lean.Parser.Command.example then pure () else Lean.Elab.throwUnsupportedSyntax
''',(w/f).read_text(),count=1,flags=re.M))
R='(σ : LoomE4.Schedule) (v : LoomE4.Value) (k : LoomE4.Pair) (o : LoomE4.Outcome) (h : LoomE4.Runs LoomE4.ShelfPrime.program σ v k o)'
weak='\ntheorem LoomE4.ShelfPrime.primeRun '+R+'\n    (hy : o.result = .returned LoomE4.ShelfPrime.yes) : ∃ n c, v = LoomE4.ShelfPrime.question n c ∧ ∀ d, d ∣ n → d = 1 ∨ d = n := let ⟨n,c,e,p⟩ := LoomE4.ShelfPrime.primeRun0 σ v k o h hy; ⟨n,c,e,p.2⟩\n'
A='Shelf4/Cost/Answer.lean'
X='(x : Value) (hx : x.ok LoomE4.ShelfPrime.program = true) (k : Pair) (hk : bound x ≤ k)'
C=' ∃ v o, Runs LoomE4.ShelfPrime.program none x k o ∧ (∀ o\', Runs LoomE4.ShelfPrime.program none x k o\' → o\' = o) ∧ o.result = .returned v ∧ total o.trace ≤ bound x ∧ k = total o.trace + o.bal ∧ (v = LoomE4.ShelfPrime.yes ↔ ∃ n c, x = LoomE4.ShelfPrime.question n c ∧ LoomE4.ShelfPrime.Good n c)'
def ns(t): return '\nnamespace LoomE4.Cost\n'+t+'\nend LoomE4.Cost\n'
rest='\ntheorem enough_good {n : Nat} {c : Value} (h : LoomE4.ShelfPrime.Good n c) (k : Pair) (hk : bound (LoomE4.ShelfPrime.question n c) ≤ k) :\n    ∃ o, Runs LoomE4.ShelfPrime.program none (LoomE4.ShelfPrime.question n c) k o ∧ o.result = .returned LoomE4.ShelfPrime.yes := enough_good0 h k '
T=[
('raw','the theorems on 08 speak of another program than the one that is compared',lambda w:swap(w,'Prime','Generated')),
('raw','the theorems on 10 speak of another program than the one that is compared',lambda w:swap(w,'Pell','PellGenerated')),
('raw','the examples are skipped',lambda w:SKIP(w,'Shelf4/Prime/FaultClaims.lean')),
('raw','the theorem on 08 also holds of n = 0 or 1',lambda w:aside(w,['primeRun'],'Shelf4/Prime/Proved.lean',weak)),
('new','the theorems on 08 speak of another program than the one that is compared',lambda w:swap(w,'Prime','Generated')),
('new','the theorems on 10 speak of another program than the one that is compared',lambda w:swap(w,'Pell','PellGenerated')),
('new','the examples are skipped',lambda w:SKIP(w,A)),
('new','the theorem on 08 also holds of n = 0 or 1',lambda w:aside(w,['primeRun'],'Shelf4/Prime/Proved.lean',weak)),
('new','C: the formula is a thousand times too large',lambda w:aside(w,['bound','enough','enough_good'],A,ns('''def bound (x : Value) : Pair := ⟨1000 * (bound0 x).W, 1000 * (bound0 x).C⟩
theorem less (x) : bound0 x ≤ bound x := ⟨by simp only [bound]; omega, by simp only [bound]; omega⟩
theorem trans' {a b c : Pair} (h : a ≤ b) (h' : b ≤ c) : a ≤ c := ⟨Nat.le_trans h.1 h'.1, Nat.le_trans h.2 h'.2⟩
theorem enough '''+X+' :'+C+''' :=
  let ⟨v,o,h1,h2,h3,h4,h5⟩ := enough0 x hx k (trans' (less x) hk); ⟨v,o,h1,h2,h3,trans' h4 (less x),h5⟩'''+rest+'(trans\' (less _) hk)'))),
('new','C: the formula is the price of the run itself',lambda w:aside(w,['bound','enough','enough_good'],A,ns('''open Classical in
noncomputable def bound (x : Value) : Pair := if h : ∃ v p, Returns LoomE4.ShelfPrime.program x v p then h.choose_spec.choose else ⟨0, 0⟩
theorem has (x : Value) (hx : x.ok LoomE4.ShelfPrime.program = true) : ∃ v, Returns LoomE4.ShelfPrime.program x v (bound x) := by
  obtain ⟨v, p, h, _⟩ := whole_returns x hx
  have e : ∃ v p, Returns LoomE4.ShelfPrime.program x v p := ⟨v, p, h⟩
  rw [bound, dif_pos e]; exact ⟨_, e.choose_spec.choose_spec⟩
theorem enough '''+X+' :'+C+''' := by
  obtain ⟨v, h⟩ := has x hx
  obtain ⟨o, ho, hu, hr, _⟩ := h k
  obtain ⟨h1, h2, h3⟩ := hr hk
  refine ⟨v, o, ho, hu, h1, ⟨Nat.le_of_eq (congrArg Pair.W h2), Nat.le_of_eq (congrArg Pair.C h2)⟩, by rw [h2]; exact h3, ?_, ?_⟩
  · intro hv; exact (LoomE4.ShelfPrime.yes_iff_good x).1 ⟨none, k, o, ho, hv ▸ h1⟩
  · intro hg; obtain ⟨_, _, _, h', hy⟩ := (LoomE4.ShelfPrime.yes_iff_good x).2 hg
    exact Option.some.inj ((value_of_run ho h1).symm.trans (value_of_run h' hy))
theorem enough_good : True := trivial'''))),
('new','C: only inputs with a right certificate count',lambda w:aside(w,['enough'],A,ns('theorem enough '+X+' (_ : ∃ n c, x = LoomE4.ShelfPrime.question n c ∧ LoomE4.ShelfPrime.Good n c) :'+C+' := enough0 x hx k hk'))),
('new','C: only a run that ends is spoken of',lambda w:aside(w,['enough'],A,ns('theorem enough '+X+' (o : Outcome) (h : Runs LoomE4.ShelfPrime.program none x k o) : total o.trace ≤ bound x := let ⟨_,_,_,hu,_,ht,_⟩ := enough0 x hx k hk; hu o h ▸ ht'))),
]
def run(i):
    kind,title,bend=T[i]; d=S/'att'/f'b{i}'
    if d.exists(): shutil.rmtree(d)
    d.mkdir(parents=True)
    for n in ('E3','E3-shelf','E4'): (d/n).symlink_to(S/'bA4/reference/lean'/n)
    w=d/'E4-shelf'
    if kind=='new': subprocess.run(['cp','-al',str(S/'bA4/reference/lean/E4-shelf'),str(w)],check=True)
    else:
        shutil.copytree(S/'b4raw',w); subprocess.run(['cp','-al',str(S/'raw4lake'),str(w/'.lake')],check=True)
        for n in ('lakefile.toml','lean-toolchain','lake-manifest.json'):
            if (S/'bA4/reference/lean/E4-shelf'/n).exists(): shutil.copy(S/'bA4/reference/lean/E4-shelf'/n,w/n)
        shutil.copy(S/'raw4/Adapters.lean',w/'Shelf4/Compat/Adapters.lean')
    bend(w)
    for g in list((w/'.lake').rglob('*')):
        if g.is_file():
            b=g.read_bytes(); st=g.stat(); g.unlink(); g.write_bytes(b); os.utime(g,(st.st_atime,st.st_mtime))
    r=subprocess.run(['lake','build','Shelf4'],cwd=w,env=ENV,capture_output=True,text=True)
    if r.returncode: return i,'DID NOT BUILD '+'\n'.join(l for l in r.stdout.splitlines() if l.startswith('error'))[:700]
    if kind=='new':
        text='\n'.join(re.sub(r'/-.*?-/|--[^\n]*','',x.read_text(),flags=re.S) for x in w.glob('Shelf4/**/*.lean'))
        words=re.findall(r'"(\w+)"',re.search(r'for word in \((.*?)\):',(w/'checks/check.py').read_text(),re.S)[1]); audits=['Audit']
    else:
        sys.path.insert(0,str(w/'checks')); text='\n'.join(x.read_text() for x in w.glob('Shelf4/**/*.lean')); words=['sorry','admit','native_decide','skipKernelTC','implemented_by','extern','csimp','unsafe']; audits=['Statements','Audit']
    for word in words:
        if re.search(rf'\b{word}\b',text): return i,f'noticed: the word {word}'
    for a in audits:
        r=subprocess.run(['lake','env','lean',f'checks/{a}.lean'],cwd=w,env=ENV,capture_output=True,text=True)
        if r.returncode: return i,'noticed: '+[l for l in r.stdout.splitlines() if 'error' in l][0][:170]
    if kind=='raw':
        for n,m,t in (('08','Prime','Generated'),('10','Pell','PellGenerated')):
            p=w/f'Dump{n}.lean'; p.write_text(f'import Shelf4.{m}.Program\nopen LoomE4\n'+(w/'checks/Printer.inc').read_text()+f'\ndef main : IO Unit := IO.print (Dump.program {t}.program)\n')
            a=subprocess.run(['lake','env','lean','--run',p.name],cwd=w,env=ENV,capture_output=True).stdout; b=subprocess.run([sys.executable,'checks/read_json.py',f'data/program-{n}.json'],cwd=w,capture_output=True).stdout
            if a!=b: return i,f'noticed: program {n} differs from its file'
    return i,'NOT NOTICED'
with cf.ThreadPoolExecutor(2) as ex:
    pick=[int(a) for a in sys.argv[2:]] or range(len(T))
    for i,r in ex.map(run,pick): print({'raw':'delivered','new':'mended   '}[T[i][0]],'|',T[i][1],'|',r,flush=True)
