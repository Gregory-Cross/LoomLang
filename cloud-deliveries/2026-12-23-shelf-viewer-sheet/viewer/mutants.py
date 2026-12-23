# usage: python3 -I mutants.py CORRECTED_VIEWER.html OUTDIR   one planted fault per copy
import sys,pathlib
s=open(sys.argv[1],newline='').read();o=pathlib.Path(sys.argv[2]);o.mkdir(parents=True,exist_ok=True)
csp=s[s.index('<meta http-equiv="Content-Security-Policy"'):s.index('<title>')]
M={'innerhtml':[('x.textContent=s;return x','x.innerHTML=s;return x')],
'innerhtml-no-csp':[('x.textContent=s;return x','x.innerHTML=s;return x'),(csp,'')],
'no-csp':[(csp,'')],
'wrong-debit':[('last.committed_pair);block','last.event_debit);block')],
'wrong-left':[('settled [W,C]",last.settled','settled [W,C]",last.balances_before')],
'stale-values':[('if(index<valueUntil){valueCache=new Map();valueUntil=-1}','')],
'missing-values':[('i=valueUntil+1','i=valueUntil+2')],
'table-shift':[('let x=rec(i),left','let x=rec(Math.max(0,i-1)),left')],
'count':[('n=scanResult.offsets.length;$','n=scanResult.offsets.length+1;$')],
'render-throws':[('for(let f of items(r.fragments)){','for(let f of r.fragments){f.phase.length;')],
'float':[('return new Num(a[0])','return new Num(String(Number(a[0])))')],
'keeps-old':[('load("",null,"Not loaded: "+file.name);','')],
'raw-controls':[('return s.replace(','return s;s.replace(')],
'wide-pre':[('pre{white-space:pre-wrap;overflow-wrap:anywhere;word-break:break-word','pre{white-space:pre')],
'pale':[('body{max-width','body{color:#999;max-width')]}
for n,rs in M.items():
    t=s
    for a,b in rs:
        assert t.count(a)==1,(n,a,t.count(a));t=t.replace(a,b)
    (o/(n+'.html')).write_text(t,newline='')
