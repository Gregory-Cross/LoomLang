"""Ten changes in the delivered folder (text, reader, statement), each in a copy: which file stops the build, or none?
usage: ten.py FOLDER_E3-text"""
import sys, tempfile, shutil, importlib.util
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
F=Path(sys.argv[1]).resolve()
sys.dont_write_bytecode=True
sp=importlib.util.spec_from_file_location("check",F/"checks/check.py"); check=importlib.util.module_from_spec(sp); sp.loader.exec_module(check)
T,C,A,R,M="texts/nested.c.txt","Text/CText.lean","Text/Assumed.lean","Text/Right.lean","Text/Model.lean"
rows=[
("text: `written` names row 2 twice",[(T,"written[]={2,4,0}","written[]={2,2,0}")],"Real"),
("text: `written` in the other order",[(T,"written[]={2,4,0}","written[]={4,2,0}")],"none: free by L4"),
("text: the sweep begins one cell lower",[(T,"size_t i=8;","size_t i=7;")],"Real"),
("text: two calls on one line",[(T,"if(!a1_step(r,&f,1)) goto stop;\n","if(!a1_step(r,&f,1)) goto stop; ")],"Real"),
("reader: parent and position exchanged in `print`",[(C,"num r.parent, num r.position, quoted","num r.position, num r.parent, quoted")],"Real"),
("reader: the comparison with the characters left out",[(C,"t.plain && t.print = text.toList","t.plain")],"CText"),
("reader: `plain` lets every sign pass",[(C,"s.all fun c => c.isAlphanum || c == '_' || c == '.' || c == ' ' || c == '-'","s.all fun _ => true")],"some file should"),
("statement: without the literals of the offer",[(R,"(has : p.body.Has o.pool) (taken","(has : True) (taken")],"Right"),
("statement: exit 0 even if a limit was met",[(R,"((M.view (M.run text o).1).limit = false → M.exit text o = 0) := by\n  obtain","(M.exit text o = 0) := by\n  obtain")],"Right"),
("statement: one more supposition, false of every computer: a step never meets a limit",[(A,"  r_exit : ","  r_never : ∀ {text o t}, M.Taken text o t → ∀ i s, (M.view (M.call text o (.step i) s).1).limit = (M.view s).limit\n  r_exit : "),
   (M,"  r_exit {text","  r_never T i s := by\n    simp only [model, id]; unfold modelCall; repeat' split\n    all_goals rfl\n  r_exit {text")],"some file should"),
]
def one(row):
    what,edits,due=row
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp)/"E3").symlink_to(F.parent/"E3"); copy=Path(tmp)/"E3-text"; shutil.copytree(F,copy,symlinks=True)
        for f,old,new in edits:
            t=(copy/f).read_text(); assert t.count(old)==1,(what,t.count(old)); (copy/f).write_text(t.replace(old,new))
        got=check.whole(copy)
    return f"{what}\n    due: {due}; stops: {f'{got[1]} line {got[2]}: {got[3][:90]}' if got else 'NOTHING, build and audit pass'}"
if __name__=="__main__":
    with ThreadPoolExecutor(3) as e: print("\n".join(e.map(one,rows)))
