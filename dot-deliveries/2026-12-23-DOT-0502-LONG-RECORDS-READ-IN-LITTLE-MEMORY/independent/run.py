import pathlib,subprocess,json,sys,resource
p=pathlib.Path(__file__).resolve().parent
resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3))
faults=['healthy','balance','prefix','commit-copy','analysis-stack','quote-price','event-kind','quote-omitted','fragment-order','projection','wrong-arithmetic']
rows=[]
for fault in faults:
 with subprocess.Popen([sys.executable,'-B',str(p/'synthetic.py'),fault],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL) as gen:
  try:
   r=subprocess.run([sys.executable,'-B',str(p.parent/'delivery/reader.py')],stdin=gen.stdout,capture_output=True,timeout=25)
   gen.stdout.close()
   row=json.loads(r.stdout);row.update(fault=fault,reader_exit=r.returncode)
  except subprocess.TimeoutExpired:
   row={'fault':fault,'status':'NOT RUN timeout'};gen.kill()
  rows.append(row);print(fault,row['status'],row.get('lines'),flush=True)
(p/'RESULTS.json').write_text(json.dumps(rows,indent=2)+'\n')
