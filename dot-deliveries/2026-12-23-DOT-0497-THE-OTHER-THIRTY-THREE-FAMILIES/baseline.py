import pathlib,sys,json,importlib.util
q=pathlib.Path(sys.argv[1]).resolve();p=q/'inputs/compiler/m2/editions/E3/tests/run.py';spec=importlib.util.spec_from_file_location('suite',p);s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s);d=s.load();out={}
for r in d['expected']:
 n=r['name']; raw=d['documents'][n][:-1]
 for o,w in r['answers'].items():
  got=s.ask_evaluator(str(q/'build/evaluator'),raw,o)
  out[n+':'+o]='different' if s.judge(w,d['records'].get((n,o)),got,s.due_words(w),[]) else 'same'
(q/'delivery/FROZEN-BASELINE.json').write_text(json.dumps(out)+'\n')
