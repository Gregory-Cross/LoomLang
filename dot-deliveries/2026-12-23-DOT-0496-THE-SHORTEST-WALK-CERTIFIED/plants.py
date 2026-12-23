import sys,json,tempfile,subprocess,pathlib
p=pathlib.Path(sys.argv[1]); orig=json.loads(p.read_text())
cases=[('IneqOff','finiteEdge','s056'),('ForwardOff','forward','s000'),('EndpointOff','finite','s125')]
print('import ShortestShelf\nimport LoomE3.Total\nopen LoomE3')
for name,func,site in cases:
 o=json.loads(p.read_text()); o['program']['definitions'][func]['sites'][site]=['literal','true']
 f=tempfile.NamedTemporaryFile(mode='w',suffix='.json'); json.dump(o,f); f.flush()
 s=subprocess.check_output([sys.executable, str(pathlib.Path(__file__).with_name('generate.py')),f.name],text=True)
 s=s.replace('import LoomE3.Programs.Edges\n','').replace('LoomE3.ShortestShelf','LoomE3.'+name)
 print(s)
