"""Parsed corpus vocabulary; no raw substring searching."""
import json,re,pathlib,sys,collections
RX=re.compile(r'^[A-Za-z_][A-Za-z0-9_.-]*$')
# Explicit discriminator slots, not general strings. Dynamic maps separate.
FIXED={'access','kind','observer','phase','event','route','size_pass','sweep','profile','method','reason','classification','position_check','result_source','category','cause','detail','operation','transition','axis','limiting_scope','price_row','scope','schedule','selection','origin','after','scheduled_stage'}
def discover(folder):
 keys={};tags={};dynamic={};other={}
 def add(dst,w,path,file):
  row=dst.setdefault(w,{'count':0,'example':file,'paths':set()});row['count']+=1;row['paths'].add('/'.join(path))
 def rec(x,path,f):
  if type(x)is dict:
   for k,v in x.items():
    # Only these known maps have data-defined member names.
    add(dynamic if path and path[-1] in ('choices','head_coverage') else keys,k,path,f);rec(v,path+[k],f)
  elif type(x)is list:
   for i,v in enumerate(x):
    # identity array tags, not arbitrary label values
    if i==0 and type(v)is str and v in ('formed','canonical','builtin'):add(tags,v,path+['0'],f)
    if i==1 and type(v)is str and len(x)==2 and x[0] in ('canonical','builtin'):add(tags,v,path+['1'],f)
    if path and path[-1]=='possible_effects' and type(v)is str and RX.fullmatch(v):add(tags,v,path+['*'],f)
    rec(v,path+['*'],f)
  elif type(x)is str and RX.fullmatch(x):
   if path and path[-1]=='cause' and not (len(path)>1 and path[-2]=='report'):add(other,x,path,f)
   elif path and (path[-1] in FIXED or len(path)>1 and path[-2]=='head_coverage'):add(tags,x,path,f)
   else:add(other,x,path,f)
  elif x is None or type(x)is bool:add(tags,'null' if x is None else 'true' if x else 'false',path,f)
 for p in sorted(folder.glob('*.jsonl')):
  for line in p.read_bytes().split(b'\n'):
   if line:rec(json.loads(line),[],p.name)
 def cv(d):return {k:{"count":v['count'],"example":v['example'],"paths":sorted(v['paths'])}for k,v in sorted(d.items())}
 return {'fixed_keys':cv(keys),'fixed_tags':cv(tags),'dynamic_keys':cv(dynamic),'short_data_or_unclassified_tokens':cv(other)}
if __name__=='__main__':
 print(json.dumps(discover(pathlib.Path(sys.argv[1])),ensure_ascii=False,indent=2))
