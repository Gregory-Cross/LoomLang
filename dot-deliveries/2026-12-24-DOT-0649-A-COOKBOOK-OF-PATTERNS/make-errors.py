from pathlib import Path
import sys,json
src,dst=map(Path,sys.argv[1:3]);dst.mkdir(exist_ok=True)
def tuple_input(d):
 d['pool']['empty']=['tuple',[]];d['admissions']['input']='empty'
def bad_read(d):d['program']['definitions']['main']['sites']['body'][1]='main.missing'
def bad_call(d):d['program']['definitions']['main']['sites']['body'][1]='missing'
def bad_get(d):
 s=d['program']['definitions']['main']['sites'];p=s['body-at'][1];d['pool'][p]=3
def wrong_length(d):
 key=next(k for k,v in d['pool'].items() if v==2);d['admissions']['input']=key
 # remove unused tuple and its other leaf; no duplicate/unused pool error
 d['pool']={key:2}
def bad_let(d):d['program']['definitions']['main']['sites']['body-left'][1]='main.doubl'
def bad_case(d):d['program']['definitions']['main']['sites']['body'][2]=2
def short(d):d['grant']['W']=1
fns=[bad_read,tuple_input,tuple_input,tuple_input,bad_call,bad_get,wrong_length,bad_let,bad_case,short]
for i,f in enumerate(fns,1):
 p=next(src.glob(f'{i:02}-*-small.json'));d=json.loads(p.read_text());f(d)
 if i in (2,3,4):
  # preserve literals reachable in program; remove only the former unused input if not referenced.
  del d['pool']['3']
 (dst/p.name.replace('-small','-mistake')).write_text(json.dumps(d,separators=(',',':'))+'\n')
