import subprocess,sys,json,pathlib,tempfile
S=pathlib.Path(sys.argv[1]);T=S/'dl/short.py'
H="start d t\nprofile a4-pair\ngrant 20000 3000\ninput x\nselect main.entry 1\npool x 5\npool two 2\npool one 1\npool zero 0\n"
def ev(b):
    p=subprocess.run([str(S/'ev/evaluator'),'d/t','ordinary','program-stdin',str(len(b))],input=b,capture_output=True,timeout=20)
    if p.returncode:return 'evaluator REFUSED: '+p.stderr.decode().strip()[:150]
    r=json.loads(p.stdout.splitlines()[-1]); 
    if r['kind']=='pre-entry':return 'before run: '+r['report']['cause']
    paid=[json.loads(l).get('committed_pair') for l in p.stdout.splitlines()]; paid=[x for x in paid if x][-1]
    return json.dumps(r['projection'].get('result',r['projection']),ensure_ascii=False)+' '+str(paid)
def go(n,src):
    d=pathlib.Path(tempfile.mkdtemp());(d/'a').write_bytes(src.encode())
    p=subprocess.run([sys.executable,str(T),str(d/'a'),str(d/'b')],capture_output=True)
    print(f'{n:34}','tool refused: '+p.stderr.decode().strip() if p.returncode else 'tool ACCEPTS; '+ev((d/'b').read_bytes().rstrip(b"\n")))
M=H+"entry main\n"
body="def main(x) = r\nr = if a > b then yes else no\na = local main.x\nb = literal two\nyes = literal one\nno = literal zero\nend\n"
go('plain',M+body)
go('comment hides a line U+2028',H.replace('pool two 2\n','# the bound is 2\u2028pool two 9\n')+"entry main\n"+body)
go('comment hides a line U+0085',H.replace('pool two 2\n','# the bound is 2\u0085pool two 9\n')+"entry main\n"+body)
go('comment hides a line FF',H.replace('pool two 2\n','# the bound is 2\x0cpool two 9\n')+"entry main\n"+body)
go('label lies: two is 9',H.replace('pool two 2','pool two 9')+"entry main\n"+body)
go('no-break spaces',M+body.replace('r = if a > b','r = if\u00a0a > b'))
go('BOM','\ufeff'+M+body)
g="def main(x) = r\nr = %s\nt = compare a b\na = local main.x\nb = literal two\nyes = literal one\n%send\n"
go('guard .. else none (site none)',M+g%('guard t order.0 then yes else none','none = literal zero\n'))
go('match .. else none (site none)',M+g%('match t order 0:yes else none','none = literal zero\n'))
go('match .. else none, no site',M+g%('match t order 0:yes else none',''))
go('guard order.7',M+g%('guard t order.7 then yes else no','no = literal zero\n'))
go('guard ordr.0',M+g%('guard t ordr.0 then yes else no','no = literal zero\n'))
go('two arms same number',M+g%('match t order 0:yes 0:no else w','no = literal zero\nw = literal one\n'))
go('analysis as operand',M+"def main(x) = s\ns = add r c\nc = literal one\n"+body.split('\n',1)[1])
go('two labels, one value',H+"pool uno 1\nentry main\n"+body)
go('def without parameters',M+"def k() = q\nq = literal one\nend\n"+body)
go('option redeclared',H+'declarations [["option",3]]\nentry main\n'+body)
go('choice declared twice',H+'declarations [["c",3],["c",3]]\nentry main\n'+body)
go('pool case number too big',H+'pool e ["tuple",[]]\npool k ["case","truth",2,5,"e"]\nentry main\n'+body.replace('literal zero','literal k'))
go('pattern var twice',M+'def f(p,q) rules\nrule [["var","v"],["var","v"]] => c\nc = local f.r0.v\nend\ndef main(x) = r\nr = call f a b\na = local main.x\nb = literal two\nend\n')
go('site called rule',M+"def main(x) = rule\nrule = add a b\na = local main.x\nb = literal two\nend\n")
go('site called end',M+"def main(x) = end\nend = add a b\na = local main.x\nb = literal two\nend\n")
go('fold sub from right',H+"entry main\ndef main(x) = r\nr = call f a\na = local main.x\nend\nfold-range f(n) sub zero one zero\n")
go('fold with seed two, mul',H+"entry main\ndef main(x) = r\nr = call f a\na = local main.x\nend\nfold-range f(n) mul zero one one\n")
go('fold-tuple called at 1',H.replace('pool x 5','pool x ["tuple",["one","two","one"]]')+"entry main\ndef main(x) = r\nr = call f a b\na = local main.x\nb = literal one\nend\nfold-tuple f(t,i) add zero one zero\n")
go('fold-tuple called past end',H.replace('pool x 5','pool x ["tuple",["one","one"]]').replace('["one","one"]','["one","two","one"]').replace('20000','3000')+"pool nine 9\nentry main\ndef main(x) = r\nr = call f a b\na = local main.x\nb = literal nine\nend\nfold-tuple f(t,i) add zero one zero\n")
