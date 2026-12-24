"""Changes P1 to P5 once more, in the cleaned files. usage: replant.py FOLDER OBJECTS LEAN WORK"""
import sys,re,shutil,subprocess,os,difflib
from pathlib import Path
fold,obj,lean,work=[Path(x).resolve() for x in sys.argv[1:5]]
M='Meaning Program Columns Zeros Rearranged Search Steps Input Run Sound Answered'.split();ALL=M
def word(ms,a,b):return [(m,re.compile(r'(?<![\w.])'+a+r'(?!\w)'),b) for m in ms]
END='\nend LoomE4.Network\n'
W="(∀ xs : List Nat, xs.length = n → List.Perm"
P={'P0':[],
'P1':word(['Zeros','Rearranged'],'SortedN','SortedN0')+[('Zeros',END,'\ndef SortedN (_xs : List Nat) : Prop := False\n'+END),
  ('Sound','    · exact badAll_setbit_witness n cs (starts n) (starts_init n) (starts_bound n) j ht','    · have h := badAll_setbit_witness n cs (starts n) (starts_init n) (starts_bound n) j ht\n      exact ⟨h.1, h.2.1, h.2.2.1, id⟩')],
'P2':word(['Zeros','Rearranged','Input','Run'],'valid','valid0')+[('Input',END,'''
def valid (n : Nat) (cs : List Cmp) : Prop :=
  valueOf program 10 [.nat n, netVal cs, .nat cs.length, .nat 0] = some (.nat 1)
theorem cmps_inj {cs ds : List Cmp} (h : cs.map cmpVal = ds.map cmpVal) : cs = ds := by
  induction cs generalizing ds with
  | nil => cases ds <;> simp_all
  | cons c cs ih => cases ds with
    | nil => simp at h
    | cons d ds =>
      simp only [List.map_cons, List.cons.injEq, cmpVal, Value.tuple.injEq, Value.nat.injEq, and_true] at h
      rw [Prod.ext h.1.1 h.1.2, ih h.2]
theorem valid_old {n : Nat} {cs : List Cmp} (h : valid n cs) : valid0 n cs := by
  obtain ⟨ds, he, _, hv⟩ := valid_extract n (cs.map cmpVal) (by simpa [valid, netVal] using h)
  exact cmps_inj (Value.tuple.inj he) ▸ hv
'''+END),('Sound','refine ⟨n, cs, ?_, hv, ?_⟩','refine ⟨n, cs, ?_, (by rw [valid, ← hcs, hcl]; exact h1.1), ?_⟩'),
  ('Sound','  rw [run_sem n cs hv]','  have hv := valid_old hv\n  rw [run_sem n cs hv]'),
  ('Answered','(hk : k ≤ cs.length) (hv : valid n cs)','(hk : k ≤ cs.length) (hv : valid0 n cs)'),
  ('Answered','valid_from_true n cs 0 (Nat.zero_le _) hv','valid_from_true n cs 0 (Nat.zero_le _) (valid_old hv)')],
'P3':word(['Zeros'],'binary','binary0')+word(['Zeros'],'zeroOne','zeroOne0')+word(['Zeros'],'badAll_setbit_witness','badAll_setbit_witness0')+[('Zeros',END,'''
def binary (_xs : List Nat) : Prop := True
theorem zeroOne (n : Nat) (cs : List Cmp) :
    sorts n cs ↔ ∀ xs : List Nat, xs.length = n → binary xs → SortedN (run cs xs) :=
  ⟨fun h xs hx _ => h xs hx, fun h xs hx => h xs hx trivial⟩
theorem badAll_setbit_witness (n : Nat) (cs : List Cmp) (columns : List Nat)
    (hinit : initial n columns) (hb : bounded (2^n) columns) (j : Nat)
    (hs : (badAll (2^n) (runPacked cs columns)).testBit j = true) :
    j < 2^n ∧ (inputBits n j).length = n ∧ binary (inputBits n j) ∧ ¬ SortedN (run cs (inputBits n j)) :=
  have h := badAll_setbit_witness0 n cs columns hinit hb j hs
  ⟨h.1, h.2.1, trivial, h.2.2.2⟩
'''+END)],
'P4':[('Sound','(hr : Runs program σ v k out) (o','(hr : Runs program σ v k out) (_hk : k = ⟨0, 0⟩) (o'),
  ('Answered',' obtain ⟨n, cs, hv, hvalid, _⟩ := check_run_sound σ v k out hr o ho ht',''' obtain ⟨n, cs, hv, hvalid, _⟩ := check_extract v o (by rcases ht with rfl|⟨j, rfl⟩ <;> simp [Value.none, option, yes, no])
   (by rcases ht with rfl|⟨j, rfl⟩ <;> simp [invalid, yes, no]) (value_of_run hr ho)''')],
'P5':[('Sound@check_run_sound',W,W.replace('→','→ List.Pairwise (fun a b => a ≤ b) xs →')),
  ('Sound','  exact ⟨n, cs, hv, hvalid, he.symm ▸ hs⟩','  subst he\n  exact ⟨n, cs, hv, hvalid, hs.imp (fun h => ⟨h.1, fun xs hx _ => h.2 xs hx⟩) id⟩')]}
print('| Change | Files before Pins | Pins |\n|---|---|---|')
for name,eds in P.items():
    d=work/name;shutil.rmtree(d,ignore_errors=True);shutil.copytree(obj,d/'obj');shutil.rmtree(d/'obj/Network');(d/'obj/Network.olean').unlink(missing_ok=True);(d/'obj/Network').mkdir();(d/'Network').mkdir()
    env={**os.environ,'LEAN_PATH':str(d/'obj'),'LEAN_NUM_THREADS':'1'};diff='';bad=''
    for m in M+['Pins']:
        old=t=(fold/'Network'/(m+'.lean')).read_text()
        for mm,a,b in eds:
            mm,_,at=mm.partition('@')
            if mm!=m:continue
            if hasattr(a,'sub'):assert a.search(t),(name,m,a);t=a.sub(b,t);continue
            i=t.index('theorem '+at) if at else 0;assert t.count(a,i)>=1,(name,m,a);t=t[:i]+t[i:].replace(a,b,1)
        diff+=''.join(difflib.unified_diff(old.splitlines(1),t.splitlines(1),'a/'+m,'b/'+m,n=0));f=d/'Network'/(m+'.lean');f.write_text(t)
        p=subprocess.run([str(lean),'-j1','-s65536','--root='+str(d),str(f),'-o',str(d/'obj/Network'/(m+'.olean'))],env=env,capture_output=True,text=True);s=p.stdout+p.stderr
        if m!='Pins' and (p.returncode or 'sorry' in s):bad=m+': '+s[:900];break
    (work/(name+'.diff')).write_text(diff);shutil.rmtree(d/'obj')
    print(f"| {name} | {'build' if not bad else 'FAIL '+bad} | "+('' if bad else 'fails at lines '+', '.join(dict.fromkeys(re.findall(r'Pins\.lean:(\d+):\d+: error',s))) if p.returncode else 'builds')+' |',flush=True)
