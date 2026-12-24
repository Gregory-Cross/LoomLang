"""Post-freeze capture/diagnosis. Uses bound emitter only to obtain subject texts.
Reader is never adapted. The diagnostic counts balanced node and image fields
using frozen lexer; it cannot establish acceptance.
"""
import ast,collections,hashlib,json,pathlib,random,re,sys
sys.dont_write_bytecode=True
sys.set_int_max_str_digits(0)
root=pathlib.Path(sys.argv[1])
out=pathlib.Path(sys.argv[2])
sys.path.insert(0,str(root/'compiler/m2/machine'))
import a1_emit
import read_text as rt
h=lambda b:hashlib.sha256(b).hexdigest()
# Extract the exact previous card's draw function, not its old checker or test harness.
previous=next(root.glob('dot-deliveries/*0536*/experiment.py'))
module=ast.parse(previous.read_text()); draw=next(x for x in module.body if isinstance(x,ast.FunctionDef) and x.name=='draw')
ns={'random':random};exec(compile(ast.Module(body=[draw],type_ignores=[]),'draw','exec'),ns)
draw=ns['draw']
def raw(x):return (json.dumps(x,separators=(',',':'),ensure_ascii=False)+'\n').encode()
def count_fields(text):
    # Diagnostic only: use data-table prefix, not body tokenization.
    # This does not repair reader or accept a text.
    end=re.search(r'(?m)^static const image [A-Za-z_][A-Za-z_0-9]*=.*?;',text)
    if end is None:raise ValueError('no image declaration on one line')
    table_text=text[:end.end()]
    tokens,ws=rt.lex(table_text)
    v=[t.value for t in tokens]
    i=v.index('nodes')
    while v[i]!='=':i+=1
    p=rt.Parser(tokens);p.i=i+1
    rows=p.balanced('{','}')
    counts=[len(rt.enclosed(r)) for r in rt.enclosed(rows)]
    j=next(i for i in range(len(v)-2) if v[i:i+3]==['image','program','='])
    p.i=j+3;im=len(rt.enclosed(p.balanced('{','}')))
    return collections.Counter(counts),im,rt.print_back({'tokens':tokens,'end':ws})==table_text
def no_rules(d):
    try:return not any('rules' in x for x in d['program']['definitions'].values())
    except (KeyError,AttributeError,TypeError):return False
def main():
    counts=collections.Counter(); examples=[]
    panels=[('E3',[(p.stem,p.read_bytes()[:-1]) for p in sorted((root/'compiler/m2/editions/E3/tests/documents').glob('*.json'))]),('drawn',[(str(i),raw(draw(i))) for i in range(500)])]
    with (out/'diagnostic.tsv').open('w') as f:
        f.write('panel\tname\tstart_sha\ttext_sha\treader\tfirst_reason\tnode_counts\timage_columns\ttable_lexical_roundtrip\n')
        for panel,items in panels:
            for name,data in items:
                counts[panel,'offered']+=1
                try:d=json.loads(data)
                except Exception:
                    counts[panel,'malformed JSON']+=1;continue
                if not no_rules(d):counts[panel,'rules or missing program']+=1;continue
                counts[panel,'no rules shape']+=1
                try:b=a1_emit.emit(data,'production')[0];b=b.encode() if isinstance(b,str) else b
                except Exception as e:
                    counts[panel,'emitter refused']+=1
                    f.write('\t'.join([panel,name,h(data),'-','NO TEXT',type(e).__name__,'-','-','-'])+'\n');continue
                counts[panel,'emitted']+=1
                t=b.decode()
                try:rt.parse(t);answer='ACCEPT';why=''
                except Exception as e:answer='OUTSIDE';why=str(e).replace('\n',' ')[:200]
                counts[panel,answer]+=1
                try:
                    c,im,rtok=count_fields(t)
                    counts[panel,'node columns '+str(sorted(c))]+=1
                    counts[panel,'image columns '+str(im)]+=1
                    counts[panel,'table lexical roundtrip '+str(rtok)]+=1
                except Exception as e:
                    c={};im='?';rtok=False
                    counts[panel,'diagnostic outside '+type(e).__name__]+=1
                f.write('\t'.join(map(str,[panel,name,h(data),h(b),answer,why,dict(c),im,rtok]))+'\n')
                if len(examples)<10 and panel=='drawn' and len(b)<12000:
                    examples.append((name,data,b))
    (out/'diagnostic-summary.json').write_text(json.dumps([(*k,v) for k,v in sorted(counts.items())],indent=2)+'\n')
    # Save ten public generated specimens in scratch for independent grammar-only review.
    review=out.parent/'review-texts';review.mkdir(exist_ok=True)
    for i,(name,data,b) in enumerate(examples):
        # five unchanged, five hand-specified one-change controls, no unsafe execution.
        if i in (1,3,5,7,9):
            b=b.replace(b'goto stop;',b'goto body;',1)
        assert (review/f'text-{i:02}.c').read_bytes()==b
    print(json.dumps([(*k,v) for k,v in sorted(counts.items())],indent=2))
if __name__=='__main__':main()
