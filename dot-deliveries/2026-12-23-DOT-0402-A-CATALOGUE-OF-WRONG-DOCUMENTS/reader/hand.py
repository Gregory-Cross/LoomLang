import json,pathlib,copy,hashlib
p=pathlib.Path(__file__).parent
g={"batch":"reader","start":"one","context":{"admission":"A0","admission_map":"M0","build":"B0","descriptors":{"canonical":"K0","hash":"H0","profile":"a3b-pair"},"export":"b","program":"P0","schedule":"no-external-interruption","scope":"serial-root"},"pool":{"two":2},"admissions":{"input":"two"},"offered":["input"],"grant":{"W":4,"C":1},"declarations":[],"program":{"entry":"main","definitions":{"main":{"parameters":["x"],"root":"r","sites":{"r":["local","main.x"]}}}},"selection":["main","r",1],"builtin_pool":[]}
def raw(x): return json.dumps(x,ensure_ascii=False,separators=(",",":")).encode()
b=raw(g); (p/'good.json').write_bytes(b)
def change(edit):
 x=copy.deepcopy(g);edit(x);return raw(x)
cases=[
("negative-zero", b.replace(b'"two":2',b'"two":-0',1),"PI The document: canonical natural numeral; reader error both"),
("leading-zero",b.replace(b'"two":2',b'"two":02',1),"PI The document: canonical natural numeral; reader error both"),
("escape",b.replace(b'"start":"one"',b'"start":"on\\u0065"',1),"PI The document: no escapes; reader error both"),
("duplicate-member",b.replace(b'"W":4',b'"W":4,"W":4',1),"PI The document: duplicate object member; reader error both"),
("unknown-member",change(lambda x:x['grant'].update({'N':0})),"PI fixed grant object only W,C; tool error both"),
("wrong-number-kind",change(lambda x:x['pool'].update({'two':'2'})),"PI pool natural or supported tuple/case, not string; tool error both"),
("missing-limit",change(lambda x:x['grant'].pop('C')),"PI grant and E3-d: missing C pre-entry refusal with record (not tool error), both"),
("unresolved-local",change(lambda x:x['program']['definitions']['main']['sites'].__setitem__('r',['local','main.y'])),"PI resolved local reference: document check, not evaluator value error"),
("zero-visit",change(lambda x:x.__setitem__('selection',['main','r',0])),"PI selection positive for linked-exact; ordinary ignores semantic fault; linked-exact pre-entry refusal per E3"),
("duplicate-parameter-site",change(lambda x:x['program']['definitions']['main'].__setitem__('parameters',['r'])),"NOT use: simultaneously renames binder and unresolved local, not one-rule. Replace with extra offered handle below.")
]
cases[-1]=("extra-offered",change(lambda x:x['offered'].append('input')),"PI E3 one offered handle: repeated existing handle also duplicates offered list, explicitly two constraints may coincide; single edit, not certified isolated")
for n,bad,note in cases:
 (p/(n+'.json')).write_bytes(bad)
 print(n,hashlib.sha256(bad).hexdigest(),note)
