import importlib.util,subprocess,os,sys
S='$S/';D=S+'leanclone/reference/lean/E4'
sp=importlib.util.spec_from_file_location('f',D+'/checks/faults.py');m=importlib.util.module_from_spec(sp);sys.dont_write_bytecode=True;sp.loader.exec_module(m)
t=['no fault']+[f[1] for f in m.FAULTS];print(len(m.FAULTS),'entries')
env={**os.environ,'TMPDIR':S+'ftmp','ELAN_HOME':S+'elan','PATH':S+'elan/bin:'+os.environ['PATH']};os.makedirs(S+'ftmp',exist_ok=True)
ps=[subprocess.Popen(['taskset','-c',str(i),'python3','-B','checks/faults.py',*t[i::4]],cwd=D,env=env,stdout=open(S+f'leanlogs/10b-faults-cpu{i}.log','w'),stderr=subprocess.STDOUT) for i in range(4)]
print([p.wait() for p in ps])
