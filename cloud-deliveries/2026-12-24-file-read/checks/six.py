"""six.py TREE [N...]: six faults of mine in rules, reader and join. TREE has patches 33 to 36 and a built reference/lean/E4. For each fault: which check notices it, and with what words?
Needs lake and lean in the PATH; a gigabyte of disk and 2 GB of memory for each fault that runs at once (three)."""
import os,re,shutil,subprocess,sys,tempfile,time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
T=Path(sys.argv[1]).resolve(); W,D,O='LoomE4/Written.lean','LoomE4/Decode.lean','LoomE4/WrittenOne.lean'; S='LoomE4/WrittenStart.lean'
F=[ # title, [(file, text, instead)]
 ('control: nothing changed',[]),
 ('1 rules: W is construction and C is work',[(W,'Has grant "W" (.num s.allowance.W) ∧ Has grant "C" (.num s.allowance.C)','Has grant "W" (.num s.allowance.C) ∧ Has grant "C" (.num s.allowance.W)')]),
 ('2 rules: the width of a number is free again, proofs mended',[(W,'(hw : s.toList.length = w)','(hw : True)'),(S,'exact .digits ht hw hd','exact .digits ht trivial hd')]),
 ('3 reader: two labels may hold one content',[(D,'  if repeated pool then bad "two pool labels with one content"\n','')]),
 ('4 reader: what follows the document is passed over',[(D,'borrow "E3/LoomE3/Decode.lean" from read until build\n','borrow "E3/LoomE3/Decode.lean" from read until build\n  reading "if skip rest = [] then" as "if skip rest = skip rest then"\n')]),
 ('5 rules, reader and kernel\'s rules at once: the operands of an operation exchanged, proofs mended',[(W,'.prim ⟨f, o⟩ op l\' r\'','.prim ⟨f, o⟩ op r\' l\''),
   (D,'return .prim s op left (← if l == r then pure left else expr cx d scope r)','return .prim s op (← if l == r then pure left else expr cx d scope r) left'),
   ('LoomE4/CodedRules.lean','some (.prim ⟨nm f, nm o⟩ op l r)','some (.prim ⟨nm f, nm o⟩ op r l)')]),
 ('6 join: a run of a file is a run without its planned interruption',[(O,'Runs a.program a.schedule a.input a.allowance o','Runs a.program none a.input a.allowance o')])]
def one(f):
    title,ch=f; t0=time.time(); say=[]
    with tempfile.TemporaryDirectory() as t:
        t=Path(t); (t/'reference/lean').mkdir(parents=True)
        for n in ('E3','E4'): shutil.copytree(T/'reference/lean'/n,t/'reference/lean'/n,symlinks=True)
        for n in ('compiler','docs','examples'): os.symlink(T/n,t/n)
        shutil.copytree(T/'reference/ocaml',t/'reference/ocaml')
        e=t/'reference/lean/E4'
        for p,a,b in ch:
            s=(e/p).read_text(encoding='utf-8'); assert s.count(a)==1,(title,p,s.count(a)); (e/p).write_text(s.replace(a,b),encoding='utf-8')
        env={**os.environ,'LEAN_NUM_THREADS':'2'}
        def run(n,*c):
            r=subprocess.run(c,cwd=e,env=env,capture_output=True,text=True); o=r.stdout+r.stderr
            l=[x for x in o.split('\n') if re.search('error|^moved|differ|WRONG|other than|wrong',x)] or o.strip().split('\n')[-1:]
            say.append('   %-14s %s'%(n,'passes' if r.returncode==0 else 'NOTICED: '+' | '.join(x[:150] for x in l[:4]))); return r.returncode==0
        if run('lake build','lake','build'):
            run('Statements','lake','env','lean','checks/Statements.lean'); run('fingerprints',sys.executable,'-B','../E3/checks/fingerprints.py'); run('testset (9)',sys.executable,'-B','checks/testset.py')
    return '%s (%d s)\n%s'%(title,time.time()-t0,'\n'.join(say))
pick=[f for i,f in enumerate(F) if len(sys.argv)<3 or str(i) in sys.argv[2:]]
with ThreadPoolExecutor(3) as x:
    for r in x.map(one,pick): print(r,flush=True)
