# usage: corrections.py THIRD SECOND CORRECTIONS.md : is each new text there once, the old one gone, and what else differs in the four pages
import difflib,re,sys
T,A,C=sys.argv[1:]; rd=lambda p:open(p,encoding='utf8').read()
W=[(m[1],m[2],*re.findall(r'```text\n(.*?)\n```',m[4],re.S)) for m in re.finditer(r'## (\w+) · (\S+) · (\w+)\n(.*?)(?=\n## |\Z)',rd(C),re.S)]
assert len(W)==17
for k,f,o,n in W:
    a,b=rd(A+'/'+f),rd(T+'/'+f); print(k,f,'old in second',a.count(o),'new in third',b.count(n),'old left',b.replace(n,'').count(o))
for f in sorted({w[1] for w in W}):
    a=rd(A+'/'+f)
    for _,g,o,n in W:
        if g==f: a=a.replace(o,n)
    d=[x for x in difflib.unified_diff(a.split('\n'),rd(T+'/'+f).split('\n'),lineterm='',n=0) if x[0]=='+' and x[:3]!='+++']
    print('==',f,'changed lines beyond the 17:',len(d)); [print('  ',x[:160]) for x in d]
