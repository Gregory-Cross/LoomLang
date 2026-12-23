"""Forty frozen authoring-error cases; expected reason fragment before parse."""
import json,pathlib,sys
import notation as N
p=pathlib.Path(sys.argv[1]);base='entry main\nconst one 1\ndef main(x) root sum\n a = read x\n b = literal one\n sum = add(a,b)\nend\n'
def rep(a,b):return base.replace(a,b,1)
cases=[
 ('missing entry',rep('entry main\n',''),'entry declaration'),
 ('duplicate entry',rep('entry main','entry main\nentry main'),'one entry'),
 ('bad token',rep('read x','read !'),'word, quoted'),
 ('quoted malformed',rep('read x','read "x'),'word, quoted'),
 ('missing end',rep('end\n',''),'end'),
 ('unknown top',rep('entry main','start main'),'entry, const'),
 ('missing entry target',rep('entry main','entry ghost'),'plain unary entry'),
 ('entry arity zero',rep('main(x)','main()'),'plain unary entry'),
 ('duplicate param',rep('main(x)','main(x,x)'),'distinct parameter'),
 ('reserved parameter',rep('main(x)','main(entry)'),'without dot or reserved'),
 ('parameter site collision',rep('main(x)','main(a)'),'parameter name distinct'),
 ('duplicate def',base+'def main(y) root a\n a = read y\nend\n','unique definition'),
 ('wrong def suffix',rep('root sum','foo sum'),'root SITE or rules'),
 ('reserved site',rep(' a = read x',' entry = read x'),'reserved entry'),
 ('duplicate site',rep(' b = literal one',' a = literal one'),'fresh site'),
 ('missing equals',rep(' a = read x',' a read x'),'='),
 ('unknown operation',rep('add(a,b)','multiply(a,b)'),'read, literal'),
 ('primitive arity',rep('add(a,b)','add(a)'),'two primitive'),
 ('primitive missing close',rep('add(a,b)','add(a,b'),' )'.strip()),
 ('extra line tokens',rep('read x','read x y'),'end of line'),
 ('unknown binder',rep('read x','read q'),'in-scope binder'),
 ('unknown declared literal',rep('literal one','literal two'),'declared constant'),
 ('negative constant',rep('const one 1','const one -1'),'natural numeral'),
 ('duplicate constant',rep('const one 1','const one 1\nconst one 2'),'unique const'),
 ('duplicate choice',rep('const one 1','const one 1\nchoice v 2\nchoice v 2'),'unique choice'),
 ('unresolved child',rep('add(a,b)','add(a,c)'),'defined child'),
 ('unreachable child',rep('sum = add(a,b)','sum = add(a,a)'),'reachable site'),
 ('self site cycle',rep('sum = add(a,b)','sum = add(sum,b)'),'acyclic'),
 ('get arity',rep('add(a,b)','get(a)'),'2 child'),
 ('length arity',rep('add(a,b)','length(a,b)'),'1 child'),
 ('let arity',rep('add(a,b)','let(a)'),'2 child'),
 ('duplicate tuple labels',rep('add(a,b)','tuple(v:a,v:b)'),'distinct tuple field'),
 ('unknown call',rep('add(a,b)','call other(a,b)'),'defined called'),
 ('call arity mismatch',rep('add(a,b)','call main(a,b)'),'positive matching'),
 ('nullary call',rep('add(a,b)','call main()'),'positive matching'),
 ('missing else',rep('add(a,b)','choose(a,order,0:b)'),'explicit else'),
 ('duplicate branch',rep('add(a,b)','choose(a,order,0:b,0:b,else:-)'),'distinct choice'),
 ('out-of-range branch',rep('add(a,b)','choose(a,order,3:b,else:-)'),'in-range covered'),
 ('branch coverage',rep('add(a,b)','choose(a,order,0:b,else:-)'),'in-range covered'),
 ('rule in plain def',rep(' a = read x',' rule var(x) -> a\n a = read x'),'rule in a ruled'),
]
assert len(cases)==40
# Preserve fixture and expected before invoking parse.
(p/'delivery/DIAGNOSTIC-FREEZE.json').write_text(json.dumps([dict(name=k,text=t,expected=e) for k,t,e in cases],indent=2)+'\n')
for key,t,exp in cases:
 try:N.parse(t);msg='ACCEPTED';ok=False
 except N.Error as e:msg=str(e);ok=exp in msg
 print(json.dumps(dict(name=key,expected=exp,actual=msg,match=ok)),flush=True)
