from pathlib import Path
import subprocess,json,hashlib,re
P=Path(__file__).parent;Q=P.parent;D=next((Q/'inputs/dot-deliveries').glob('*0302*'));repo=Q.parent/'public-queue-r4/repo.git';base='dcb7e1195994d6e46c964d49a40f652890a6df68'
def sha(b):return hashlib.sha256(b).hexdigest()
for x in json.loads((D/'evaluator/DEPENDENCIES.json').read_bytes())['files']:
 p=x['path']
 if not (p=='reference/ocaml/run.py' or p.startswith('reference/ocaml/src/')):continue
 b=subprocess.check_output(['git','--git-dir='+str(repo),'show',base+':'+p]);actual=sha(b);print('MATCH' if actual==x['sha256'] and len(b)==x['bytes'] else 'CHANGED',p,x['sha256'],actual,x['bytes'],len(b))
# Name existence only, not file body; for link/patch targets
tree=subprocess.check_output(['git','--git-dir='+str(repo),'ls-tree','-r','--name-only',base]).decode().splitlines()
(P/'base-tree-paths.txt').write_text('\n'.join(tree)+'\n')
