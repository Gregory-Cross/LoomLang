"""Candidate offer envelope; PIEnvelope and exact descriptor evidence must be supplied by reviewer.
No installed acceptance is asserted. Builds only data against E3-a fields from listed pages.
"""
import json,sys
from pathlib import Path
P=Path(__file__).resolve().parent
base=json.loads((P/'PROGRAM.json').read_text())
ops=['zadd','zsub','zmul','zcmp','neg','abs','zdiv']
op=sys.argv[1] if len(sys.argv)>1 else 'zdiv'
x=int(sys.argv[2]) if len(sys.argv)>2 else -5
y=int(sys.argv[3]) if len(sys.argv)>3 else -2
assert op in ops and -30<=x<=30 and -30<=y<=30
def signed(x):return ('zsign',int(x<0),abs(x))
v=('zcmd',ops.index(op), signed(x) if op in ['neg','abs'] else (signed(x),signed(y)))
pool=base['pool'].copy()
by={0:'n0',1:'n1',():'empty',('option',0,()):'none'}
count={'zsign':2,'zcmd':7,'option':2}
def install(z):
    if z in by:return by[z]
    if isinstance(z,int):
        assert z>=0;e=z
    elif len(z)==3 and isinstance(z[0],str):
        e=['case',z[0],count[z[0]],z[1],install(z[2])]
    else:e=['tuple',[install(a) for a in z]]
    label='p'+str(len(pool));assert label not in pool
    by[z]=label;pool[label]=e;return label
label=install(v)
d={'batch':'DOT0260','start':'signed-sample','context':{'admission':'desk-admission','admission_map':'desk-map','build':'desk-model-only',
      'descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'integer-helper',
      'schedule':'no-external-interruption','scope':'serial-root'},
   'pool':pool,'admissions':{'input':label},'offered':['input'],'grant':{'W':10000,'C':10000},
   'declarations':base['declarations'],'program':base['program'],'selection':['main','entry',1],
   'builtin_pool':base['builtin_pool']}
print(json.dumps(d,ensure_ascii=False,separators=(',',':')))
