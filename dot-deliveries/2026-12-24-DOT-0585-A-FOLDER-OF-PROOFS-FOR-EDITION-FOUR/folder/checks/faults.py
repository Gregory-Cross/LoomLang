"""Ten separately isolated faults. Does not edit any sibling source or original object."""
from pathlib import Path
import tempfile, shutil, os
from check import HERE, ROOT, bad_proof

# Each definition mutation is a distinct example; semantic failure not only pin mismatch.
DEFS=[
 ("01 prime row terminal allows arbitrary product","Shelf4.Prime.Tree",
  "| done {n g fs prev} : GoodRows n g fs fs.length prev (n - 1)",
  "| done {n g fs prev acc} : GoodRows n g fs fs.length prev acc"),
 ("02 one becomes prime","Shelf.Prime.Lucas","Prop := 2 ≤ n ∧ ∀ d","Prop := 1 ≤ n ∧ ∀ d"),
 ("03 interior completed period allowed","Shelf.Pell.Period",
  "r::r'::rs => rowOK d a0 u r ∧ 1<r.2.1 ∧ checkedRows",
  "r::r'::rs => rowOK d a0 u r ∧ 1≤r.2.1 ∧ checkedRows"),
 ("04 odd period not doubled","Shelf.Pell.Period",
  "else (2*u.p*u.p+1,2*u.p*u.q)","else (u.p,u.q)"),
 ("05 wrong first branch","Shelf4.Meaning",
  "if i = j then ev call (v :: env) e else evArms",
  "if i ≤ j then ev call (v :: env) e else evArms"),
 ("06 prime multiplication becomes addition","Shelf4.Prime.Program",
  '(.prim ⟨"mul", "n0"⟩ .mul','(.prim ⟨"mul", "n0"⟩ .add'),
 ("07 Pell positive tag becomes negative","Shelf4.Pell.Program",
  '(.cas ⟨"pair", "s18"⟩ ⟨"pell", 3⟩ 0','(.cas ⟨"pair", "s18"⟩ ⟨"pell", 3⟩ 1'),
 ("08 exact Pell price off by one","Shelf4.Pell.Prices",
  "⟨2355,140⟩","⟨2354,140⟩"),
]
# When a changed definition still compiles, this independent small proposition must reject or the mutated program dump must differ.
EXTRA={
 "02":'import Shelf.Prime.Lucas\nopen LoomE3.ShelfPrime\nexample : ¬PrimeNat 1 := by intro h; have hh:=h.1; omega\n',
 "03":'import Shelf.Pell.Period\nopen LoomE3.Pell LoomE3.Pell501\nexample : ¬ checkedRows 2 1 (LoomE3.Pell.start 1) [(1,1,2),(1,1,2)] := by simp [checkedRows,rowOK,LoomE3.Pell.start,next]\n',
 "04":'import Shelf.Pell.Period\nopen LoomE3.Pell501\nexample : answer 2 1 1=(3,2) := by simp [answer,LoomE3.Pell.state,LoomE3.Pell.start]\n',
}
def replace(text,a,b):
    if text.count(a)!=1:raise ValueError("fault text not unique: "+a)
    return text.replace(a,b)
def faults(build):
    results=[]
    for title,module,old,new in DEFS:
        key=title[:2];f=build.find(module);text=f.read_text()
        with tempfile.TemporaryDirectory(prefix="loom-e4-fault-",dir=build.work) as tmp:
            tmp=Path(tmp);src=tmp/(module.replace(".","/")+".lean");src.parent.mkdir(parents=True)
            # Off-by-one numeral occurs in theorem statement and exact computation grant; both.
            if key=="08":
                assert text.count(old)==2
                mutant=text.replace(old,new)
            else:mutant=replace(text,old,new)
            src.write_text(mutant)
            shutil.copytree(build.obj,tmp/"oleans",copy_function=os.link)
            obj=tmp/"oleans"/(module.replace(".","/")+".olean");assert obj.exists();obj.unlink()
            extra={"LEAN_PATH":str(tmp/"oleans")}
            code,s,_=build.run([build.lean,"-j1","-s65536","--root="+str(tmp),src,"-o",obj],extra,positive=False,label=title)
            if code:
                # A timeout/fatal cap is not a semantic refusal.
                if code<=0 or code in (124,137) or any(x in s.lower() for x in ("out of memory","maximum heartbeats","unknown module prefix","does not exist","could not execute","must be contained in root directory")):raise RuntimeError("fault not conclusively noticed "+title+"\n"+s[-2000:])
                print(s[-500:]);results.append((title,"kernel rejected mutated definition/proof"));continue
            if key in ("06","07"):
                n="08" if key=="06" else "10"
                raw=build.dump(n,extra);ok=raw!=build.expected(n)
                if not ok:raise RuntimeError("mutated program still matches "+title)
                results.append((title,"independent resolved constructor comparison rejected"));continue
            if key not in EXTRA:raise RuntimeError("fault compiled but no discriminant: "+title)
            test=tmp/"Control.lean";test.write_text(EXTRA[key])
            # Control must check on clean dependency before it can discriminate.
            build.script(test,label=title+" healthy control")
            code,s,_=build.script(test,extra,positive=False,label=title+" changed control")
            if not code or code<0:raise RuntimeError("fault not noticed "+title)
            results.append((title,"healthy control failed with mutated definition"))
    # Statement and forbidden proof bypass controls.
    with tempfile.TemporaryDirectory(prefix="loom-e4-statement-") as tmp:
        f=Path(tmp)/"Control.lean"
        text=(HERE/"checks/Statements.lean").read_text()
        f.write_text(replace(text,"2 ≤ n ∧ ∀ d : Nat, d ∣ n","3 ≤ n ∧ ∀ d : Nat, d ∣ n"))
        code,s,_=build.script(f,positive=False,label="09 false strengthened prime header")
        if code<=0 or code in (124,137) or "must be contained in root directory" in s.lower():raise RuntimeError("statement fault not noticed")
        print(s[-500:])
        results.append(("09 false strengthened prime header","kernel rejected"))
    text=(HERE/"Shelf4/Pell/Contract.lean").read_text()+"\nexample : False := sorry\n"
    if not bad_proof(text):raise RuntimeError("proof bypass fault not noticed")
    results.append(("10 missing proof","source guard refused"))
    print("\n".join(f"{label}: {result}" for label,result in results))
    print(f"{len(results)}/10 faults noticed")
