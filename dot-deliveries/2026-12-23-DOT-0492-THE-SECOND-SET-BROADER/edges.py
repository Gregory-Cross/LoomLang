import json,pathlib,collections,sys
q=pathlib.Path(sys.argv[1]);docs=q/'inputs/compiler/m2/editions/E3/tests/documents';maxima={};hist=collections.defaultdict(collections.Counter)
def observe(k,x,name):
 hist[k][x]+=1
 if k not in maxima or maxima[k][0]<x:maxima[k]=[x,name]
def walk(x,name):
 if isinstance(x,list):
  if x and x[0]=='tuple' and len(x)==2 and isinstance(x[1],list):observe('tuple slot count (syntax or pool)',len(x[1]),name)
  for y in x:walk(y,name)
 elif isinstance(x,dict):
  for k,v in x.items():
   if k=='parameters' and isinstance(v,list):observe('parameter count',len(v),name)
   if k=='sites' and isinstance(v,dict):observe('sites per definition',len(v),name)
   walk(v,name)
 elif isinstance(x,int) and not isinstance(x,bool) and x>=0:observe('nonnegative JSON integer width (not necessarily natural value)',max(1,x.bit_length()),name)
invalid=[]
for p in docs.rglob('*.json'):
 try:walk(json.loads(p.read_text()),p.name)
 except (ValueError,UnicodeError):invalid.append(p.name)
out={k:dict(maximum=v[0],example=v[1],histogram=dict(sorted(hist[k].items()))) for k,v in maxima.items()}
out['invalid_json_skipped']=invalid
(q/'delivery/EDGE-CENSUS.json').write_text(json.dumps(out,indent=2)+'\n')
print(out)
