# Usage: python generate_plants.py <bound0496-generate.py> <shelf-program.json>
import json,sys,subprocess,tempfile,pathlib
generator=pathlib.Path(sys.argv[1]); p=pathlib.Path(sys.argv[2])
print('import ShortestShelf\nimport LoomE3.Total\nopen LoomE3')
for name,fn,site in [('BoundOff','boundedWalk','s004'),('IdOff','walk','s009'),('BranchOff','finiteEdge','s020'),('CallOff','finiteEdge','s009')]:
 o=json.loads(p.read_text()); o['program']['definitions'][fn]['sites'][site]=['literal','true']
 with tempfile.NamedTemporaryFile(mode='w',suffix='.json') as f:
  json.dump(o,f); f.flush()
  s=subprocess.check_output([sys.executable,str(generator),f.name],text=True)
  print(s.replace('import LoomE3.Programs.Edges\n','').replace('LoomE3.ShortestShelf','LoomE3.'+name))
