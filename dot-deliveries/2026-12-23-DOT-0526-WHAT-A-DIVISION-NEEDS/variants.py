from pathlib import Path
p=Path('delivery/model/blind.mjs')
s=p.read_text()
# preserve exact source when arm=old.
def rep(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
rep("import fs from 'node:fs';","import fs from 'node:fs';\nconst ARM=process.env.DIVISION_PROPOSAL||'old';\nconst RETAIN=['B','AB','B-independent'].includes(ARM), FUSED=['A','B','AB'].includes(ARM);")
rep("T=8n*bi(p);g=2n*(A*B+R);S=mn(a,b)","T=8n*bi(p)+(RETAIN?R:0n);g=RETAIN?A*B+2n*R:2n*(A*B+R);S=mn(a,b)")
rep("T=F+8n*bi(p);g=2n*F+2n*K*(3n*F+1n)+2n*B+3n;S=b===1","T=F+8n*bi(p)+(RETAIN?K:0n);g=RETAIN?(FUSED?2n*F+K*(F+1n)+B+R:F+K*(3n*F+1n)+B+R):(FUSED?4n*F+2n*K*(F+1n)+2n*B+3n:2n*F+2n*K*(3n*F+1n)+2n*B+3n);S=b===1")
rep("if(op==='divmod'){if(row==='divmod.short'){if(pass==='stage')put(1,a-1,0,'remainder-emission')}else{put(1,a-1,0,'dividend');put(2,b-1,0,'compare');if(q>0n)put(2,0,b-1,'subtract')}return s}","if(op==='divmod'){if(row==='divmod.short'){if(pass==='stage')put(1,a-1,0,'remainder-emission')}else{if(RETAIN&&pass==='stage')return s;put(1,a-1,0,'dividend');if(FUSED)put(2,0,b-1,'add-or-subtract');else{put(2,b-1,0,'compare');if(q>0n)put(2,0,b-1,'subtract')}}return s}")
rep("if(op==='mul'){put(1,0,pass==='size'?a-1:mn(a,c)-1,'column');","if(op==='mul'){if(RETAIN&&pass==='stage')return s;put(1,0,pass==='size'?a-1:mn(a,c)-1,'column');")
p.write_text(s)
