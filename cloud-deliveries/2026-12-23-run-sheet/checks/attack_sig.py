"""The tool itself is ended from outside while the program runs; what is left?"""
import subprocess,sys,os,time,signal,shutil,tempfile
S=os.getcwd()
for which in ('old','new'):
  for sig in ('SIGTERM','SIGINT','SIGHUP','SIGKILL'):
    t=tempfile.mkdtemp(dir='atk'); t=os.path.abspath(t); st=t+'/s.json'; shutil.copy('work/docs/start/first.json',st); shutil.copy('atk/player.py',t+'/player.py')
    code="import time,sys,os;open(%r,'w').write(str(os.getpid()));sys.stdin.buffer.read();time.sleep(8)"%(t+'/pid')
    open(t+'/p.py','w').write(code)
    if which=='new': cmd=[sys.executable,'-c',f"import sys,runpy;sys.argv=['x','run',{st!r},{t+'/out'!r},{t+'/p.py'!r}];src=open('new/run_sheet.py').read().replace('LEAD = []','LEAD = [sys.executable]');exec(compile(src,'x','exec'))"]
    else: cmd=[sys.executable,'old/run_sheet.py','run',t+'/out',st,'ordinary','--script',t+'/p.py','--',sys.executable]
    p=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    while not os.path.exists(t+'/pid') or not open(t+'/pid').read(): time.sleep(.02)
    time.sleep(.2); p.send_signal(getattr(signal,sig)); o,e=p.communicate(); pid=int(open(t+'/pid').read()); time.sleep(.2)
    try: os.kill(pid,0); alive='program STILL RUNS'; os.kill(pid,9)
    except OSError: alive='program ended'
    print(which,sig,'exit',p.returncode,'|',(o+e).strip().splitlines()[-1:] ,'| sheet:',os.path.exists(t+'/out/run.json'),'|',alive); shutil.rmtree(t)
