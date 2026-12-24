"""Changes to one definition or one statement of B, with proofs that still build. Who notices?
usage: plant.py E4SHELF OBJECTS LEAN WORK DELIVERY PINS [NAMES]
B's own checks here: every module builds, only the three standard axioms are printed, and B's two frame readers agree."""
import sys,shutil,subprocess,os,re,difflib
from pathlib import Path
es,obj,lean,work,dlv,pins=[Path(x).resolve() for x in sys.argv[1:7]];only=sys.argv[7:]
MODS="Read596 MaskMath Network Permutation FindMath NetProgram NetSem NetInput NetRun NetMain NetComplete".split()
OK={'propext','Classical.choice','Quot.sound'}
NOT="¬ SortedN (_root_.Net600.run cs (inputBits n j))"
def word(m,a,b):return (m,re.compile(r'(?<![\w.])'+a+r'(?!\w)'),b)
VALID='_root_.Net600.valid'
PL={}
PL['P0 nothing changed']=[]
PL['P1 SortedN is never true']=[word('Network','SortedN','SortedN0'),word('Permutation','SortedN','SortedN0'),
  ('Network','#print axioms zeroOne\n','def SortedN (_xs : List Nat) : Prop := False\n#print axioms zeroOne\n'),
  ('NetMain','    · exact badAll_setbit_witness n cs (starts n) (starts_init n) (starts_bound n) j ht',
   '    · have h:=badAll_setbit_witness n cs (starts n) (starts_init n) (starts_bound n) j ht\n      exact ⟨h.1,h.2.1,h.2.2.1,id⟩')]
# valid: "the checker said 1"
PL['P2 valid is "the program says yes to it"']=[word('Network','valid','valid0'),word('Permutation','valid','valid0'),
  ('NetInput',VALID,VALID+'0'),('NetRun',VALID,VALID+'0'),
  ('NetInput','#print axioms valid_extract\n','''def _root_.Net600.valid (n:Nat) (cs:List _root_.Net600.Cmp):Prop :=
 program.value 10 [.nat n,netVal cs,.nat cs.length,.nat 0]=some (.nat 1)
theorem cmps_inj {cs ds:List _root_.Net600.Cmp} (h:cs.map cmpVal=ds.map cmpVal):cs=ds := by
 induction cs generalizing ds with
 | nil=>cases ds <;> simp_all
 | cons c cs ih=>cases ds with
   | nil=>simp at h
   | cons d ds=>
     simp only [List.map_cons,List.cons.injEq,cmpVal,Value.tuple.injEq,Value.nat.injEq,and_true] at h
     rw [Prod.ext h.1.1 h.1.2,ih h.2]
theorem valid_old {n:Nat} {cs:List _root_.Net600.Cmp} (h:_root_.Net600.valid n cs):_root_.Net600.valid0 n cs := by
 obtain ⟨ds,he,_,hv⟩:=valid_extract n (cs.map cmpVal) (by simpa [_root_.Net600.valid,netVal] using h)
 have he:=cmps_inj (Value.tuple.inj he)
 exact he ▸ hv
#print axioms valid_extract
'''),
  ('NetMain','        refine ⟨n,cs,?_,hv,?_⟩','        refine ⟨n,cs,?_,(by rw [_root_.Net600.valid,← hcs,hcl];exact h1.1),?_⟩'),
  ('NetMain','  rw [run_sem n cs hv]','  have hv:=valid_old hv\n  rw [run_sem n cs hv]'),
  ('NetComplete',f'theorem valid_from_true (n:Nat) (cs:List Cmp) (k:Nat) (hk:k≤cs.length) (hv:{VALID} n cs)',f'theorem valid_from_true (n:Nat) (cs:List Cmp) (k:Nat) (hk:k≤cs.length) (hv:{VALID}0 n cs)'),
  ('NetComplete','valid_from_true n cs 0 (Nat.zero_le _) hv','valid_from_true n cs 0 (Nat.zero_le _) (valid_old hv)')]
PL['P3 binary is always true']=[word('Network','binary','binary0'),word('Network','zeroOne','zeroOne0'),word('Network','badAll_setbit_witness','badAll_setbit_witness0'),
  ('Network','#print axioms zeroOne0\n','''def binary (_xs : List Nat) : Prop := True
theorem zeroOne (n : Nat) (cs : List Cmp) :
  sorts n cs ↔ ∀ xs : List Nat, xs.length=n → binary xs → SortedN (run cs xs) :=
  ⟨fun h xs hx _ => h xs hx, fun h xs hx => h xs hx trivial⟩
theorem badAll_setbit_witness (n : Nat) (cs : List Cmp) (columns : List Nat)
    (hinit : initial n columns) (hb : bounded (2^n) columns) (j : Nat)
    (hs : (badAll (2^n) (runPacked cs columns)).testBit j = true) :
    j < 2^n ∧ (inputBits n j).length=n ∧ binary (inputBits n j) ∧ ¬ SortedN (run cs (inputBits n j)) :=
  have h := badAll_setbit_witness0 n cs columns hinit hb j hs
  ⟨h.1,h.2.1,trivial,h.2.2.2⟩
#print axioms zeroOne
''')]
PL['P4 the run theorem speaks only of runs with allowance 0']=[
  ('NetMain','theorem check_run_sound (σ:Schedule) (v:Value) (k:Pair) (out:Outcome)\n (hr:Runs program σ v k out)','theorem check_run_sound (σ:Schedule) (v:Value) (k:Pair) (out:Outcome)\n (hr:Runs program σ v k out) (_hk:k=⟨0,0⟩)'),
  ('NetComplete',' obtain ⟨n,cs,hv,hvalid,_⟩:=check_run_sound σ v k out hr o ho ht\n',''' obtain ⟨n,cs,hv,hvalid,_⟩:=check_extract v o (by rcases ht with rfl|⟨j,rfl⟩ <;> simp [Value.none,option,yes,no])
   (by rcases ht with rfl|⟨j,rfl⟩ <;> simp [invalid,yes,no]) (value_of_run hr ho)
''')]
Y="(∀ xs:List Nat,xs.length=n→List.Perm (_root_.Net600.run cs xs) xs∧List.Pairwise (fun a b=>a≤b) (_root_.Net600.run cs xs))"
PL['P5 a yes speaks only of inputs that are sorted already']=[('NetMain@check_run_sound',Y,Y.replace('xs.length=n→','xs.length=n→List.Pairwise (fun a b=>a≤b) xs→')),
  ('NetMain','  exact ⟨n,cs,hv,hvalid,he.symm ▸ hs⟩','  subst he\n  exact ⟨n,cs,hv,hvalid,hs.imp (fun h=>⟨h.1,fun xs hx _=>h.2 xs hx⟩) id⟩')]
PL['P6 (extra) typed_returns promises some answer, right or wrong']=[('NetComplete@typed_returns',"∧j<2^n∧(inputBits n j).length=n∧binary (inputBits n j)∧"+NOT,""),
  ('NetComplete@typed_returns',"((o=yes ∧ "+Y+")","(o=yes"),('NetComplete',' exact ⟨o,p,hp,hs⟩',' exact ⟨o,p,hp,hs.imp And.left fun ⟨j,h,_⟩=>⟨j,h⟩⟩')]
def edit(name,m,t):
    for mm,a,b in PL[name]:
        mm,_,at=mm.partition('@')
        if mm!=m:continue
        if at:
            i=t.index('theorem '+at);assert t.count(a,i)>=1,(name,m,a);t=t[:i]+t[i:].replace(a,b,1)
        elif hasattr(a,'sub'):assert a.search(t),(name,m,a);t=a.sub(b,t)
        else:assert t.count(a)>=1,(name,m,a);t=t.replace(a,b)
    return t
rows=[]
for name in PL:
    if only and name.split()[0] not in only:continue
    d=work/name.split()[0];shutil.rmtree(d,ignore_errors=True);src=d/'src';src.mkdir(parents=True);shutil.copytree(obj,d/'obj')
    for m in MODS+['GraphDump600']:(d/'obj'/(m+'.olean')).unlink()
    env={**os.environ,'LEAN_PATH':str(d/'obj'),'LEAN_NUM_THREADS':'1'};axioms=set();fail='';diff=[]
    def run(*a):
        p=subprocess.run([str(lean),'-j1','-s65536','--root='+str(src),*map(str,a)],cwd=src,env=env,capture_output=True,text=True);return p.returncode,p.stdout+p.stderr
    for m in MODS:
        old=(es/(m+'.lean')).read_text();new=edit(name,m,old);f=src/(m+'.lean');f.write_text(new)
        diff+=difflib.unified_diff(old.splitlines(1),new.splitlines(1),'a/'+m+'.lean','b/'+m+'.lean',n=1)
        c,s=run(f,'-o',d/'obj'/(m+'.olean'))
        for x in re.findall(r'depends on axioms: \[([^\]]*)\]',s):axioms|={y.strip() for y in x.split(',')}
        if c:fail=f'{m}: '+s[s.find('error'):][:700];break
    (work/(name.split()[0]+'.diff')).write_text(''.join(diff))
    if fail:rows.append((name,'NO',fail,''));print(name,'DOES NOT BUILD',fail,flush=True);continue
    g=src/'GraphDump600.lean';shutil.copy(es/'GraphDump600.lean',g)
    p=subprocess.run([str(lean),'-j1','-s65536','--run',str(g)],env=env,capture_output=True)
    q=subprocess.run([sys.executable,'-I',str(dlv/'frame-json.py'),str(dlv/'measurement/program.json')],capture_output=True)
    own=[] if axioms<=OK else ['axioms'];own+=[] if p.stdout==q.stdout and p.stdout else ['frames']
    shutil.copy(pins,src/'Pins.lean');c,s=run(src/'Pins.lean')
    lines=re.findall(r'Pins\.lean:(\d+):\d+: error',s)
    shutil.rmtree(d/'obj')
    print(f"| {name} | yes, 11 modules | {'noticed: '+' '.join(own) if own else 'silent'} | {'noticed, at lines '+', '.join(dict.fromkeys(lines)) if c else 'silent'} |",flush=True)
