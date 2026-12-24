"""Writes the ten texts."""
import re,json
from run import H,T,text,doc,B
def one(t,a,b,n=1):
    assert t.count(a)==n,(t.count(a),a); return t.replace(a,b)
def bodies(t):
    s="static __attribute__((noinline,unused)) bool definition_"; a,b,c=t.index(s+"2"),t.index(s+"1"),t.index("static __attribute__((noinline)) m1_status root"); return t[:a]+t[b:c]+t[a:b]+t[c:]
W={}
d=doc("sum"); d["pool"].update(one=2,two=1); u=B.units(d)["program.c"].decode(); W["wrong-1"]=("sum",u[u.index('#include "a1.h"'):])
W["wrong-2"]=("sum",one(text("sum"),"508","123",2))
W["wrong-3"]=("turns",one(text("turns"),'{"j3","odd.j3",NULL,LOCAL,0,0,36,1,"odd",NULL,0,1,8,','{"j3","odd.j3",NULL,LOCAL,0,0,36,1,"odd",NULL,0,0,8,'))
W["wrong-4"]=("shared",one(text("shared"),"first[]={0,1,2,2,4,5,1,2,2,4,5,11}","first[]={0,1,2,2,4,5,6,2,2,4,5,11}"))
W["wrong-5"]=("walk",one(text("walk"),"if(!a1_step(r,&f,14))","if(!a1_step(r,&f,014))"))
t=bodies(text("turns")); t=one(t,"written[]={2,9,13,21,25,28,0}","written[]={28,2,21,9,25,13,0}"); t=one(t,"701","1000",2); t=one(t,"loom_a1_sets[64]","loom_a1_sets[80]"); t=one(t,"loom_a1_positions[128]","loom_a1_positions[200]"); t=one(t,"loom_a1_positions,64,128","loom_a1_positions,80,200"); t=one(t,"loom_a1_subjects[63]","loom_a1_subjects[70]"); t=one(t,"loom_a1_subjects,63","loom_a1_subjects,70")
W["right-1"]=("turns",t)
t=text("sum"); t=re.sub(r"if\(!(a1_\w+)\(r,&f,(\w+)\)\) goto stop;",r"  if (!\1(r, &f, \2)) goto stop;",t); t=t.replace("static bool definition_1(run *","/* the sum from n down to 1 */\nstatic bool definition_1(run *",1); t=re.sub(r"\bargs_(\d+)",r"operands_of_\1",t); t=one(t,r'"\141\063\142\055\160\141\151\162"','"a3b-pair"'); W["right-2"]=("sum",t)
t=text("walk"); t=one(t,"for(size_t i=12;i-->0;) if(!a1_release(r,&f,i,true)) return false;","for(size_t i=1;i<=12u;++i) if(!a1_release(r,&f,12u-i,true)) return false;")
t=one(t,"cell pass[3]={frame[6],frame[9],{NULL,0,0}};\nframe[6]=pass[2];\nframe[9]=pass[2];","cell pass[2]={frame[6],frame[9]};\nframe[9]=frame[6]=(cell){0};"); W["right-3"]=("walk",t)
t=text("branch"); t=one(t,"if(!a1_release(r,&f,16,false)) return M1_INVALID;\nif(!a1_release(r,&f,12,false)) return M1_INVALID;\nif(!a1_release(r,&f,8,false)) return M1_INVALID;","if(!a1_release(r,&f,8,false)) return M1_INVALID;\nif(!a1_release(r,&f,12,false)) return M1_INVALID;\nif(!a1_release(r,&f,16,false)) return M1_INVALID;")
t=one(t,"if(!a1_release(r,&f,5,false)) return M1_INVALID;\nif(!a1_release(r,&f,4,false)) return M1_INVALID;","if(!a1_release(r,&f,4,false)) return M1_INVALID;\nif(!a1_release(r,&f,5,false)) return M1_INVALID;"); W["right-4"]=("branch",t)
t=text("loop"); t=one(t,"body:\nif(!a1_step(r,&f,4))","while(true) {\nif(!a1_step(r,&f,4))"); t=one(t,"goto body;\n}\nif(!a1_release(r,&f,1,false)) return false;","continue;\n}\nbreak;\n}\nif(!a1_release(r,&f,1,false)) return false;"); W["right-5"]=("loop",t)
if __name__=="__main__":
    for n,(e,t) in W.items(): (H/(n+".c.txt")).write_bytes(t.encode())
    (H/"list-ten").write_text("".join("%s %s\n"%(T/(e+".json"),H/(n+".c.txt")) for n,(e,_) in W.items()))
