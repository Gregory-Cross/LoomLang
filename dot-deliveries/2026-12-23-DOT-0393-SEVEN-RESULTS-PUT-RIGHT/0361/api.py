"""Direct public function wrapper; exact generated start and bound model support."""
import pathlib,json,sys,copy
from integrate import extract
q=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else 'q0361')
p=next((q/'inputs').rglob('2026-12-23-DOT-0332-INTEGERS-AND-FRACTIONS-CORRECTED'));sys.path.insert(0,str(p))
import library as lib
DOC=json.loads((q/'delivery'/'LIBRARY.json').read_text());NAMES=json.loads((q/'delivery'/'NAMES.json').read_text())
def wrapper(op):
 if op not in NAMES['public']:raise ValueError('not public')
 x=extract(DOC,[op],op);n=len(x['program']['definitions'][op]['parameters'])
 sites={'root':['call',op,[]]}
 labels=['zero','one','two','three','four','five','six']
 for i in range(n):
  sites['root'][2].append(f'g{i}')
  sites[f'g{i}']=['get',f'p{i}',f'i{i}'];sites[f'p{i}']=['local','main.input'];sites[f'i{i}']=['literal',labels[i]]
 x['program']['definitions']['main']={'parameters':['input'],'root':'root','sites':sites}
 x['program']['entry']='main';x['pool'].update(DOC['pool'])
 return x
def model(op,args,cap=500000):
 d=wrapper(op);m=lib.Meter(d);m.cap=cap;m.pay('entry',1,0);out=m.call('main',[tuple(args)]);return out,m
def start(op,args,key,W,C):
 return lib.make_start(wrapper(op),tuple(args),W,C,key,'direct')
def example():
 d=wrapper('add');o,m=model('add',[lib.z(2),lib.z(3)])
 x=start('add',[lib.z(2),lib.z(3)],'example-add',m.W,m.C)
 return x,o,m
if __name__=='__main__':
 x,o,m=example();(q/'delivery'/'EXAMPLE-START.json').write_bytes(lib.encode(x));print(lib.display(o),m.W,m.C,m.E)
