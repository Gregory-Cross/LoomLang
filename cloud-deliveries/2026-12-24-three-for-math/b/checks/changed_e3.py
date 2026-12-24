"""What does the check of E4-shelf say if somebody changes a file of ../E3-shelf? python3 changed_e3.py PATH/reference/lean/E4-shelf"""
import importlib.util,sys,tempfile
from pathlib import Path
home=Path(sys.argv[1]).resolve()
spec=importlib.util.spec_from_file_location("check",home/"checks/check.py");m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
CASES=[("a comment in the proofs of 12","Shelf/Poly/Proved.lean",lambda t:t.replace("/-- The input of the program:","/-- What goes in, the input of the program:",1),True),
 ("a comment in borrowed text","Shelf/Table/General.lean",lambda t:t.replace("/-! ## Outside the table -/","/-! ## Outside of the table, reworded -/",1),True),
 ("another proof of 12's theorem","Shelf/Poly/Proved.lean",lambda t:t.replace("  exact ⟨as, c, hx, h1, irreducible_of_whole hl h1 hi⟩","  have more := irreducible_of_whole hl h1 hi\n  exact ⟨as, c, hx, h1, more⟩",1),True),
 ("another proof in borrowed text","Shelf/Table/General.lean",lambda t:t.replace("read_outside hf hk, change_outside hf hk]; exact ⟨rfl, rfl⟩","read_outside hf hk, change_outside hf hk]; constructor <;> rfl",1),True),
 ("a definition under 11's theorem: the count need only be at most 2","Shelf/Planar/Rotation.lean",lambda t:t.replace("points n E u + faces E R u = edges E u + 2\n","points n E u + faces E R u ≤ edges E u + 2\n",1),False),
 ("a weaker statement in borrowed text","Shelf/Table/General.lean",lambda t:t.replace("theorem outside","theorem outside0",1)+"""
theorem LoomE3.TableShelf.outside {P : LoomE3.Program} {n m : String} {f g : Nat} (hr : P.defs[f]? = some (LoomE3.TableShelf.readDef n f)) (hc : P.defs[g]? = some (LoomE3.TableShelf.changeDef m g))
    {t : Table14.Tree LoomE3.Value} {d : Nat} {k : Table14.Key} (hf : Table14.Full d t) (hk : k.length ≠ d) (v : LoomE3.Value) :
    P.value f [LoomE3.TableShelf.encTree t, LoomE3.TableShelf.encWay k] = none := (LoomE3.TableShelf.outside0 hr hc hf hk v).1
""",False)]
bad=0
for title,f,change,passes in CASES:
    with tempfile.TemporaryDirectory() as t:
        place=m.copy(Path(t),True);p=place.parent/"E3-shelf"/f
        a=p.read_text(encoding="utf-8");b=change(a);assert a!=b,title
        p.write_bytes(b.encode("utf-8"));said=[]
        code=m.check(place,lambda x:said.extend(str(x).splitlines()))
        ok=(code==0)==passes;bad+=not ok
        print("passes " if not code else "noticed",""if ok else "WRONG",title,"|",(said or[""])[-1][:140],"|",next((l[:160] for l in said if l.startswith(("moved","error"))),""),flush=True)
print(bad,"not as expected")
