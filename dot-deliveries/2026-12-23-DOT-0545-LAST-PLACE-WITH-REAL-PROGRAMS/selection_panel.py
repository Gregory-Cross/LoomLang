import pathlib,sys,json,hashlib
q=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(q/'inputs/cloud-deliveries/2026-12-23-last-place-final/tools'));import draw
traits={i:draw.traits(draw.make(i)) for i in range(542,1542)};all_traits=set().union(*traits.values());selected=[];covered=set()
for _ in range(300):
 i=min((i for i in traits if i not in selected),key=lambda i:(-len(traits[i]-covered),i));selected.append(i);covered|=traits[i]
print(json.dumps({'seeds':selected,'all_traits':sorted(all_traits),'covered':sorted(covered),'missing':sorted(all_traits-covered)},indent=2))
