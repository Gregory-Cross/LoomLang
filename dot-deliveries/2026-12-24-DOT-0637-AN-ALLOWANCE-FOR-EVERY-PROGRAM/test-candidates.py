import pathlib,json,sys
D=pathlib.Path(__file__).parent;sys.path.insert(0,sys.argv[1])
import run
from candidate_entries import candidate
obs={(r['number'],r['n']):r for r in json.load(open(D/'MODEL.json'))}
names={'09':('09-shortest-walk','shortest'),'11':('11-planar-triangle','planarity'),'13':('13-code-distance','code'),'20':('20-colouring-certificate','value')}
count=0
for r in json.load(open(D/'PANEL.json'))+json.load(open(D/'EXTRA-PANEL.json'))+json.load(open(D/'READER-PANEL.json')):
 name,kind=names[r['number']];x=run.adapt(kind,r['data'])[0]
 got=candidate(name,x);expected=r['grant'] if 'grant'in r else obs[r['number'],r['n']]['bound']
 assert tuple(expected)==got,(name,expected,got)
 assert candidate(name,()) is None
 assert candidate(name,('bad',)) is None
 count+=1
print(count,'shape-domain formula entries match, and malformed shape controls refused',2*count)
