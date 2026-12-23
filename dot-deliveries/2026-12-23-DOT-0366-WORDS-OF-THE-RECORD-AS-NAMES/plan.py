import json,pathlib
from template import NEUTRAL
p=pathlib.Path(__file__).resolve().parent
page=set(json.loads((p/'PAGE-WORDS.json').read_text()))
obs=set(json.loads((p/'RECORD-FIXED-KEYS.json').read_text()))|set(json.loads((p/'RECORD-FIXED-TAGS.json').read_text()))
ind=['activation','FullHold','PairCheck','construction_affordable','argument_origin','natural-zero','failure_argument','unmatched-call','index-close','private_projection_accesses']
special=['','quote"name','back\\slash','Ω','é','e\u0301','🙂','line\u2028sep','para\u2029sep','a b','a/b','a~b','name.with.dot','(',')',',','⟨','⟩','tab\tname','n'*4096,'r0','b0']
def legal(role,name):
 if '"'in name or '\\'in name or any(ord(c)<32 for c in name):return False,'wire lexical restriction'
 if role=='choice':
  if any(c in name for c in '.(),⟨⟩'):return False,'choice delimiter restriction'
  if name in ('option','order','truth'):return False,'reserved builtin declaration'
  return True,'declared choice, including empty'
 if not name or '.'in name:return False,'nonempty, no dot'
 if role in ('parameter','site') and name=='entry':return False,'reserved entry'
 return True,'identifier'
def rows():
 allnames=sorted(page|obs|set(ind)|set(special))
 for i,n in enumerate(allnames):
  for role in NEUTRAL:
   ok,reason=legal(role,n)
   yield {'id':f'n{i:04d}-{role}','role':role,'name':n,'expect_legal':ok,'basis':reason,'page':n in page,'observed':n in obs,'independent':n in ind,'special':n in special,'kind':'success'}
 # targeted unmatched-call template for rendered negative result and rejected tag paths.
 for i,n in enumerate(sorted(set(ind)|{'formed','interned','definition','failure','matched','unmatched','choice','entry'})):
  for role in ('choice','definition','entry_definition'):
   ok,reason=legal(role,n)
   if ok:yield {'id':f'f{i:02d}-{role}','role':role,'name':n,'expect_legal':True,'basis':'unmatched failure contrast','page':n in page,'observed':n in obs,'independent':n in ind,'special':False,'kind':'unmatched'}
 # Built-in declaration impossible, actual built-in choice use separately tested.
 for name in ('option','order','truth'):
  yield {'id':'builtin-'+name,'role':'choice','name':name,'expect_legal':True,'basis':'existing builtin, not alpha renamed declaration','page':True,'observed':True,'independent':False,'special':False,'kind':'success','builtin':True}
if __name__=='__main__':
 for r in rows():print(json.dumps(r,ensure_ascii=False,separators=(',',':')))
