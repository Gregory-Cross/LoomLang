"""First, mechanical pass: B's files to one namespace and new modules. usage: first.py STAGE_E4SHELF OUT"""
import re,sys
from pathlib import Path
s=Path(sys.argv[1]);o=Path(sys.argv[2])/'Network';o.mkdir(parents=True,exist_ok=True)
MAP={'Zeros':'Network','Rearranged':'Permutation','Columns':'MaskMath','Search':'FindMath','Program':'NetProgram','Steps':'NetSem','Input':'NetInput','Run':'NetRun','Sound':'NetMain','Answered':'NetComplete','Meaning':'Shelf4/Meaning'}
back={'Shelf4.Meaning':'Meaning','Read596':'Meaning',**{v:k for k,v in MAP.items()}}
def space(t):
    out=[]
    for l in t.split('\n'):
        m=re.match(r' *',l).end();h,b=l[:m],l[m:]
        if '"' not in b:
            b=re.sub(r' *(:=|=>|∧|∨|→|↔|∣) *',r' \1 ',b).strip() if b else b
            b=re.sub(r'(?<=[\w✝\'])(:)(?=[A-Z_(¬∀∃])',' : ',b);b=re.sub(r'(?<=\)):(?=[A-Z_])',' : ',b)
            b=re.sub(r' *<;> *',' <;> ',b)
        out.append((h+b).rstrip())
    return '\n'.join(out)
def wrap(l,w=138):
    out=[];cur='';q=False;last=-1
    for c in l:
        cur+=c
        if c=='"':q=not q
        if c==' ' and not q:last=len(cur)
        if len(cur)>w and last>8:out.append(cur[:last].rstrip());cur='  '+cur[last:];last=-1
    return '\n'.join(out+[cur])
def program(t):
    keep=[l for l in t.split('\n') if not re.match(r'(noncomputable def frame_|theorem sem_|  rw \[val_|  rfl|def onOrder|set_option)',l)]
    keep=[re.sub(r'^def (body_\w+)\s*: Expr := ',r'def \1 : Expr := ',re.sub(r'^def (\w+):',r'def \1 : ',l)) for l in keep]
    return '\n'.join(wrap(l) for l in keep)
for new,old in MAP.items():
    t=(s/(old+'.lean')).read_text()
    t=re.sub(r'^#print axioms.*\n','',t,flags=re.M)
    t=re.sub(r'^import (\S+)$',lambda m:'import '+('Network.'+back[m[1]] if m[1] in back else m[1]),t,flags=re.M)
    t=re.sub(r'^open (_root_\.Net600|Mask600|LoomE4)\n','',t,flags=re.M)
    t=re.sub(r'\b(namespace|end) (Net600|Mask600|Find600|LoomE4\.Net600)\b',r'\1 LoomE4.Network',t)
    t=re.sub(r'_root_\.Net600\.|Mask600\.|Find600\.','',t)
    if new=='Meaning':t=t.replace('namespace LoomE4','namespace LoomE4.Network').replace('end LoomE4','end LoomE4.Network')
    t=t.replace('ev P.value','ev (valueOf P)').replace('ev program.value','ev (valueOf program)').replace('Program.value','valueOf').replace('P.value','valueOf P').replace('program.value','valueOf program')
    if new=='Program':t=program(t)
    elif new!='Meaning':t=space(t)
    t=re.sub(r'body(_raw)? sem_(\w+) frame_\2',r'body\1 val_\2 body_\2',t)
    (o/(new+'.lean')).write_text(t.rstrip('\n')+'\n')
