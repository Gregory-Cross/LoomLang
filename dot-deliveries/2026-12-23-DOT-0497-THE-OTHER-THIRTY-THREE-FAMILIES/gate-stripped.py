import pathlib, sys, subprocess, importlib.util,hashlib,json,os
q=pathlib.Path(__file__).resolve().parent.parent
p=q/'inputs/compiler/m2/editions/E3/tests/run.py'
s=importlib.util.spec_from_file_location('suite',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);d=m.load()
h=lambda b:hashlib.sha256(b).hexdigest()
ans=[]
for r in d['expected']:
 if r['name'] not in ('reader-a-name-ends-before-its-colon','reader-the-document-ends-too-soon'):continue
 raw=d['documents'][r['name']][:-1]
 for o,w in r['answers'].items():
  a=m.ask_evaluator(str(q/'build/evaluator'),raw,o)
  b=subprocess.run([str(q/'build/evaluator'),m.key_of(raw),o,'program-stdin',str(len(raw))],input=raw,capture_output=True,env={},cwd='/',timeout=20)
  want=m.due_words(w)
  ans.append(dict(name=r['name'],observer=o,document_sha256=h(raw), expected_exit=w['exit'],actual_exit=a[0],actual_stdout_sha256=h(a[1]),actual_stderr_bytes=len(b.stderr),actual_stderr_sha256=h(b.stderr),actual_normalized_message_sha256=h(a[2].encode()),expected_message_sha256=h(want.encode()),expected_message_bytes=len(want.encode()),normalized_exact_equal=(a[2]==want),direct_matches=(a[0]==b.returncode and a[1]==b.stdout and a[2]==b.stderr.decode().removesuffix('\n')),judged_same=m.judge(w,None,a,want,[]) is None))
(q/'delivery/GATE-STRIPPED.json').write_text(json.dumps(ans,indent=2)+'\n')
