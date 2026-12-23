import pathlib,json,gzip,subprocess,sys,shutil,tempfile,hashlib
S=pathlib.Path('../suite').resolve()
rows={r['name']:r for r in map(json.loads,open(S/'set/EXPECTED.jsonl'))}
suc='names-of-a-length-the-document-has';ref='five-grounds-in-declarations'
rec={}
for l in gzip.open(S/'set/records-today.jsonl.gz','rt'):
 n,o,t=json.loads(l)
 if n in (suc,ref):rec[n,o]=t
cases=[('empty',None,'evaluator','empty'),('missing-file',suc,'evaluator','missing'),('empty-output',suc,'evaluator','empty-output'),('both-observers-fail',suc,'evaluator','both-fail'),('void-refusal-output',ref,'evaluator','spurious'),('compiled-no-count',ref,'compiled','no-count'),('all-wait',suc,'compiled','wait'),('shortened-full-set',suc,'evaluator','exact'),('named-exact-positive',suc,'evaluator','exact')]
def main():
 out=[]
 with tempfile.TemporaryDirectory() as tmp:
  for label,n,kind,mode in cases:
   root=pathlib.Path(tmp)/label
   for v in ('set','more','rules','tools'): (root/v).mkdir(parents=True)
   shutil.copyfile(pathlib.Path('../patch-scratch/run_set.py'),root/'run_set.py')
   shutil.copyfile(S/'rules/sentences.tsv',root/'rules/sentences.tsv')
   if n:
    (root/'set/EXPECTED.jsonl').write_text(json.dumps(rows[n])+'\n')
    if mode!='missing':shutil.copyfile(S/'set'/(n+'.json'),root/'set'/(n+'.json'))
   else:(root/'set/EXPECTED.jsonl').write_text('')
   with gzip.open(root/'set/records-today.jsonl.gz','wt') as f:
    if n:
     for o in ('ordinary','linked-exact'):
      if (n,o) in rec:f.write(json.dumps((n,o,rec[n,o]))+'\n')
   (root/'more/EXPECTED.jsonl').write_text('')
   with gzip.open(root/'more/records-today.jsonl.gz','wt'):pass
   stub='OBSERVERS=("ordinary","linked-exact")\n'
   if mode=='empty-output':stub+="def evaluator(*args):return (0,b'', '')\n"
   elif mode=='both-fail':stub+="def evaluator(*args):return (2,b'', 'document error')\n"
   elif mode=='spurious':stub+="def evaluator(*args):return (2,b'{\"kind\":\"private-event\"}\\n','document has 5 pre-entry faults')\n"
   elif mode=='exact':stub+="def evaluator(program,raw,o):return (0, "+repr({o:rec[n,o].encode() for o in ('ordinary','linked-exact')})+"[o], '')\n"
   else:stub+="def evaluator(*args):return (2,b'', 'not called')\n"
   (root/'tools/observe.py').write_text(stub)
   # The stub emits a harmless tuple/string; no real compiled program invoked.
   if mode in ('no-count','wait'):
    s="class Compiled:\n def __init__(self,*args):pass\n def answers(self,n,raw,observers):\n  return "
    s+= '"waits: rules"\n' if mode=='wait' else "{o:(2,b'', 'generic reader error without count') for o in observers}\n"
    (root/'tools/compiled.py').write_text(s)
   cmd=[sys.executable,'-B','-c','import os,sys,runpy;os.cpu_count=lambda:1;sys.argv=["run_set.py"]+sys.argv[1:];runpy.run_path("run_set.py",run_name="__main__")',kind,'stub-only']
   if n and label!='shortened-full-set':cmd.append(n)
   p=subprocess.run(cmd,cwd=root,capture_output=True,text=True,timeout=20)
   # redact only ephemeral fixture temp paths in diagnostic, preserve status and exact summary.
   stdout=p.stdout.replace(tmp,'<fixture>')
   stderr=p.stderr.replace(tmp,'<fixture>').replace(sys.executable,'<python>')
   # Never include host absolute stdlib paths in the delivered log.
   tail=stderr.splitlines()[-1] if stderr else ''
   out.append({'control':label,'exit':p.returncode,'stdout':stdout,'stderr_final':tail})
 print(json.dumps(out,indent=2))
if __name__=='__main__':main()
