import run_sheet as rs
import pathlib,sys,time,json,subprocess
p=pathlib.Path(__file__).resolve().parent;res={}
for mode in ['healthy','stop-then-result','stop-then-event','missing-terminal','no-terminal','wrong-label','duplicate','no-lf','crlf','refusal','signal','stderr-fatal','descendant','paid-cut','prefix-rewind']:
 t=time.monotonic();g=p/('gen-'+mode)
 try:
  s,l=rs.run(g,p/'input.json','ordinary',[sys.executable,mode,'{observer}'],p/'emitter.py',timeout=.2 if mode=='descendant' else 5)
  rc=subprocess.run([sys.executable,str(p/'run_sheet.py'),'check',str(g)],capture_output=True);res[mode]={'ending':s['ending'],'exit':s['exit'],'timed_out':s['timed_out'],'check_exit':rc.returncode,'elapsed':round(time.monotonic()-t,3),'inspection_error':l.error}
 except Exception as e:res[mode]={'no_sheet':not (g/'run.json').exists(),'error':str(e),'elapsed':round(time.monotonic()-t,3)}
print(json.dumps(res,indent=2))
