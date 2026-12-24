"""Claims that a fault of the evaluator changes nothing, planted over the set in LOOM_TREE and a4_texts.py: no document may see one, and the control at the end must be seen.   python3 none.py"""
import subprocess,sys
import lab
P="program.ml"
C=[("field 8",[(P,'attempt := None; prepared := ""','attempt := None; ()')]),
("field 22",[(P,"      phase := 2;","      ();")]),
("bound 0",[(P,"    phase := 4;","    phase := 5;")]),("bound 19",[(P,"    phase := 3;","    phase := 4;")]),
("case 10",[(P,"|| Option.get u.supplier != paid_of o","")]),
("case 15",[(P,"&& (match u.supplier with Some p -> p.run_token==run_token | None -> u.binding<>None)","")]),
("case 35",[(P,"|| owners.dying <> 0","")]),
("order 47",[(P,"(n a) least","least (n a)")]),
("order 76",[(P,"(_loom_ord5_280077_1);\n                      (_loom_ord5_280077_2)","(_loom_ord5_280077_2);\n                      (_loom_ord5_280077_1)")]),
("order 102",[(P,"plus (Core.committed a) debit","plus debit (Core.committed a)",1)]),
("order 107",[("core.ml","Nat.add total_w w","Nat.add w total_w")]),
("bound 3, 26 and like them: every table begins with one place",None),
("control: a changed price",[(P,"plus [n b; r]","plus [n b; r; n 1]")])]
for name,e in C:
    if e is None:
        t=(lab.EV/P).read_text(); edits=[]; i=-1; s="Hashtbl.create 16"
        while (i:=t.find(s,i+1))>=0: edits.append((P,i,i+len(s),"Hashtbl.create 1"))
        name+=f" ({len(edits)})"
    else: edits=[lab.replaced(*x) for x in e]
    ev,why=lab.build(lab.WORK/"none",edits)
    if not ev: print(name,"DOESN'T COMPILE",why[:300]); continue
    s=lab.seen_by(ev,lab.e4()); p=subprocess.run([sys.executable,"-B",str(lab.TREE/"compiler/m2/development/a4_texts.py"),"--cmd",f"{ev} {{key}} {{observer}} program-stdin {{bytes}}"],capture_output=True,text=True)
    print(name,"| documents that see it:",len(s),list(s)[:3],"| texts:",p.stdout.splitlines()[-1][-40:],flush=True)
