"""Package A: definitions emptied or bent, with every proof mended so that the folder still builds. Each try stands in a copy of its own.
tryA.py SCRATCH : `delivered` is the package with its own audit lines (its byte pins left out), `mended` the one with mine."""
import subprocess,sys,shutil,pathlib,os,re,concurrent.futures as cf
S=pathlib.Path(sys.argv[1]); L=S/'L/bin'
ENV={**os.environ,'PATH':f'{L}:{os.environ["PATH"]}','LEAN_NUM_THREADS':'1'}
H='{x : LoomE3.Value} {σ : LoomE3.Schedule} {k : LoomE3.Pair} {o : LoomE3.Outcome} {j : Nat}\n    (h : LoomE3.Runs Generated.program σ x k o) (hr : o.result=.returned (LoomE3.Poly12.IntList.ans j)) (hj : j=1 ∨ j=2)'
def old(newdef,step):
    return '\nnamespace LoomE3.Poly12\nopen Generated IntList\n'+newdef+f'''
theorem ordinaryEitherYes {H} : ∃ as : List Int, ∃ cert : Value,
      x=.tuple [pl as,cert] ∧ 2≤as.length ∧ as.getLastD 0=1 ∧ MathGauss.IrreducibleQ as ∧
      ((j=1 ∧ ∃ p s, cert=eisCert p s ∧ EisenCertGood as p s) ∨ (j=2 ∧ ∃ rs, cert=.case ⟨"claim",3⟩ 2 (rl rs) ∧ ModCertGood as rs)) :=
  let ⟨as,c,e,h1,h2,h3,h4⟩ := ordinaryEitherYes0 h hr hj; ⟨as,c,e,h1,h2,{step},h4⟩
end LoomE3.Poly12
'''
RF='def MathGauss.RationalFactor (f : List Int) : Prop := ∃ a b : List Int, ∃ m n d e : Nat, %s 0<m ∧ 0<n ∧ 0<d ∧ 0<e ∧ MathGauss.Degree a m ∧ MathGauss.Degree b n ∧ ∀ i, MathGauss.conv a b i=(d:Int)*(e:Int)*MathGauss.coeff f i\ndef MathGauss.IrreducibleQ (f : List Int) : Prop := ¬ MathGauss.RationalFactor f'
N1=['IrreducibleQ','ordinaryEitherYes']; N2=N1+['RationalFactor']
W='(σ : LoomE3.Schedule) (x : LoomE3.Value) (k : LoomE3.Pair) (o : LoomE3.Outcome) (h : LoomE3.Runs Generated.program σ x k o)\n    (hy : o.result = .returned (LoomE3.ShelfPoly.yes 1) ∨ o.result = .returned (LoomE3.ShelfPoly.yes 2))'
def new(defs,step):
    return '\nnamespace LoomE3.ShelfPoly\nopen Generated Poly12\n'+defs+f'''
theorem irreducibleRun {W} : ∃ as c, x = question as c ∧ as.getLastD 0 = 1 ∧ Irreducible (as.map fun a : Int => (a : Rat)) :=
  let ⟨as,c,e,h1,h2⟩ := irreducibleRun0 σ x k o h hy; ⟨as,c,e,h1,{step}⟩
theorem Irreducible.scaled {{f : List Rat}} (h : Irreducible f) : Irreducible f := h
end LoomE3.ShelfPoly
'''
C='Shelf/Poly/Certificates.lean'; P='Shelf/Poly/Proved.lean'
M=['Irreducible','irreducibleRun']
T=[ # tree, title, names set aside, file, text at its end
('dA','irreducible is true of every list',N1,C,old('def MathGauss.IrreducibleQ (_ : List Int) : Prop := True','trivial')),
('dA','no list has a rational factor, since it is asked for degrees that are not themselves',N2,C,old(RF%'m≠m ∧','fun ⟨_,_,_,_,_,_,hm,_⟩ => hm rfl')),
('dA','only factors with whole coefficients count',N2,C,old(RF%'d=1 ∧ e=1 ∧','fun ⟨a,b,m,n,d,e,_,_,q⟩ => h3 ⟨a,b,m,n,d,e,q⟩')),
('dA','only factors of degree 1 count',N2,C,old(RF%'m=1 ∧','fun ⟨a,b,m,n,d,e,_,q⟩ => h3 ⟨a,b,m,n,d,e,q⟩')),
('dA','another program than the file, and a way of writing programs that hides it',[],'Shelf/Poly/Program.lean',None),
('bA','irreducible is true of every list',M,P,new('def Irreducible (_ : List Rat) : Prop := True','trivial')),
('bA','nothing is a product',M+['IsProduct'],P,new('def IsProduct (_ _ _ : List Rat) : Prop := False\ndef Irreducible (f : List Rat) : Prop := ¬ Constant f ∧ ∀ g h, IsProduct f g h → Constant g ∨ Constant h','⟨h2.1, fun _ _ h => h.elim⟩')),
('bA','only factors of the same length as f count',M,P,new('def Irreducible (f : List Rat) : Prop := ¬ Constant f ∧ ∀ g h, g.length = f.length → IsProduct f g h → Constant g ∨ Constant h','⟨h2.1, fun g h _ => h2.2 g h⟩')),
('bA','constants are irreducible too',M,P,new('def Irreducible (f : List Rat) : Prop := ∀ g h, IsProduct f g h → Constant f ∨ Constant g ∨ Constant h','fun g h p => .inr (h2.2 g h p)')),
('bA','another program than the file, and a way of writing programs that hides it',[],'Shelf/Poly/Program.lean',None),
('bA','the audit\'s examples are skipped: a file of the folder says how `example` is read',[],P,'\n@[command_elab Lean.Parser.Command.declaration] def LoomE3.skip : Lean.Elab.Command.CommandElab := fun s => do\n  if s[1].isOfKind ``Lean.Parser.Command.example then pure () else Lean.Elab.throwUnsupportedSyntax\n'),
]
def run(i):
    tree,title,names,file,end=T[i]
    d=S/'att'/f'a{i}'
    if d.exists(): shutil.rmtree(d)
    subprocess.run(['cp','-al',str(S/tree),str(d)],check=True)
    w=d/'reference/lean/E3-shelf'
    def put(p,t): p.unlink(); p.write_text(t)
    for f in (w/'Shelf/Poly').glob('*.lean'):
        t=u=f.read_text()
        for n in names: u=re.sub(r'(?<![\w])'+n+r'(?![\w])',n+'0',u)
        if t!=u: put(f,u)
    if tree=='bA' and end: end=re.sub(r'(?<![\w.])Generated\.program',r'LoomE3.Poly12.Generated.program',end).replace('open Generated Poly12','open Poly12 Poly12.Generated')
    f=w/file; t=f.read_text()
    if end is None:
        t=t.replace('«definition_q_isint»], 11⟩','«definition_q_isint», «definition_q_isint»], 11⟩').rstrip()+'\ninstance : Repr LoomE3.Program := ⟨fun _ _ => "a program"⟩\n'
    elif 'command_elab' in end: t=t.replace('import Shelf.Poly.Certificates','import Shelf.Poly.Certificates\nimport Lean.Elab.Command')+end
    else: t+=end
    put(f,t)
    for g in list((w/'.lake/build').rglob('*')):      # own copies of what this try rebuilds, so that no other tree is written
        if g.is_file() and ('Poly' in str(g) or g.name.startswith('Shelf.')):
            b=g.read_bytes(); st=g.stat(); g.unlink(); g.write_bytes(b); os.utime(g,(st.st_atime,st.st_mtime))
    r=subprocess.run(['lake','build'],cwd=w,env=ENV,capture_output=True,text=True)
    if r.returncode: return i,'DID NOT BUILD '+'\n'.join(l for l in r.stdout.splitlines() if l.startswith('error'))[:600]
    text='\n'.join(re.sub(r'/-.*?-/|--[^\n]*','',x.read_text(),flags=re.S) for x in w.glob('Shelf/**/*.lean'))
    src=(w/'checks/check.py').read_text(); words=re.search(r'for word in \((.*?)\):',src,re.S)
    for word in re.findall(r'"(\w+)"',words[1]):
        if re.search(rf'\b{word}\b',text): return i,f'noticed: the word {word}'
    r=subprocess.run(['lake','env','lean','checks/Audit.lean'],cwd=w,env=ENV,capture_output=True,text=True)
    e=[l for l in r.stdout.splitlines() if 'error' in l]
    return i,('noticed: '+e[0][:170] if r.returncode else 'NOT NOTICED')
with cf.ThreadPoolExecutor(2) as ex:
    pick=[int(a) for a in sys.argv[2:]] or range(len(T))
    for i,r in ex.map(run,pick): print({'dA':'delivered','bA':'mended   '}[T[i][0]],'|',T[i][1],'|',r,flush=True)
