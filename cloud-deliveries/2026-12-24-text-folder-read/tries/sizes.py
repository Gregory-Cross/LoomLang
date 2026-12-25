"""the sizes that a text may choose freely: is a run with a wrong one ever exit 0 with another record? Texts with each size at 0..4, 9, all accepted by textcheck4; gcc -O1 with address and undefined checks."""
import sys,os,re,subprocess,hashlib,concurrent.futures as cf
from pathlib import Path
sys.dont_write_bytecode=True
S=Path(os.environ["S"]); R=Path("/home/user/LoomLang/compiler/m2"); sys.path.insert(0,str(R/"machine")); import a1_bundle,a1_emit
F=S/"Wr/reference/lean/E4-text"; D=S/"mine/sz"; D.mkdir(exist_ok=True)
OBJ=[]
def one(a):
    doc,what,n=a; raw=(F/"texts"/(doc+".json")).read_bytes(); units,_=a1_bundle.bundle(raw,"production",None,0); t=units["program.c"].decode()
    k=t.index('#include "a1.h"'); h,t=t[:k],t[k:]; o=t
    if what=="tickets": m=re.search(r"loom_a1_tickets\[(\d+)\]",t)[1]; t=t.replace(f"tickets[{m}]",f"tickets[{n}]").replace(f",{m},loom_a1_tickets,",f",{n},loom_a1_tickets,")
    if what=="sets":
        m=re.search(r"loom_a1_sets\[(\d+)\]",t)
        if not m: return
        p=re.search(r"loom_a1_positions\[(\d+)\]",t)[1]; t=t.replace(f"loom_a1_sets[{m[1]}]",f"loom_a1_sets[{n}]").replace(f"loom_a1_sets,loom_a1_positions,{m[1]},{p},",f"loom_a1_sets,loom_a1_positions,{n},{p},")
        if n==0: return
    if what=="positions":
        m=re.search(r"loom_a1_positions\[(\d+)\]",t)
        if not m: return
        q=re.search(r"loom_a1_sets\[(\d+)\]",t)[1]; t=t.replace(m[0],f"loom_a1_positions[{n}]").replace(f"loom_a1_positions,{q},{m[1]},",f"loom_a1_positions,{q},{n},")
    if what=="subjects":
        m=re.search(r"open_subject loom_a1_subjects\[(\d+)\]=\{0\};\n",t)
        if not m: return
        t=t.replace(m[0],"" if n==0 else f"open_subject loom_a1_subjects[{n}]={{0}};\n").replace(f"loom_a1_subjects,{m[1]},","NULL,0," if n==0 else f"loom_a1_subjects,{n},")
    d=D/f"{doc}-{what}-{n}"; d.mkdir(exist_ok=True)
    for x,b in units.items(): (d/x).write_bytes(b)
    (d/"program.c").write_text(h+t); (d/"t.txt").write_text(t); (d/"l").write_text(f"{F}/texts/{doc}.json {d}/t.txt\n")
    v=subprocess.run([str(F/".lake/build/bin/textcheck4"),str(d/"l")],capture_output=True,text=True).stdout.split(" /")[0]
    G=["gcc","-w","-O1","-fsanitize=address,undefined","-I"+str(R/"editions/E3/tests/linux"),"-I"+str(d)]
    if not OBJ:
        for u in d.glob("*.c"):
            if u.name!="program.c": subprocess.run([*G,"-c",str(u),"-o",str(D/(u.stem+".o"))],check=True); OBJ.append(str(D/(u.stem+".o")))
    subprocess.run([*G,"-o",str(d/"x"),str(d/"program.c"),*OBJ],check=True)
    r,w=os.pipe(); p=subprocess.run([str(d/"x")],input=a1_emit.prepare(raw,"ordinary")[1],capture_output=True,pass_fds=(w,),env=dict(LOOM_M1_READY=str(w))); os.close(r); os.close(w)
    return doc,what,n,"same text" if t==o else "changed",v,p.returncode,p.stderr.decode()[:70].replace("\n"," "),hashlib.sha256(p.stdout).hexdigest()[:8]
jobs=[(d,w,n) for d in ("turns","three","sum") for w in ("tickets","sets","positions","subjects") for n in (0,1,2,3,5)]
base={d:one((d,"none",0)) for d in ("turns","three","sum")}; print(base); bad=0; tally={}
with cf.ThreadPoolExecutor(1) as ex:
    for z in ex.map(one,jobs):
        if z is None: continue
        ok=z[4]!="accepted" or z[5]!=0 or z[7]==base[z[0]][7]; bad+=not ok; k=(z[1],z[4],z[5],z[6]); tally[k]=tally.get(k,0)+1
        if not ok: print("DIFFERENT",z)
for k,v in tally.items(): print(v,k)
print("different:",bad)
