"""Applies Lean's own hints: drops unused simp arguments, renames outdated names. usage: tidy.py MODULE..."""
import re,subprocess,sys
from pathlib import Path
h=Path(__file__).resolve().parent;d=h.parent/'tree/reference/lean/E4-network/Network'
for m in sys.argv[1:]:
    for _ in range(8):
        s=subprocess.run(['bash',h/'one.sh',m],capture_output=True,text=True).stdout
        ed=[]
        for x in re.finditer(r'Network/\w+\.lean:(\d+):(\d+): warning: (?:`(\S+)` has been deprecated: Use `(\S+)`|This simp argument is unused:\n  (.*))',s):
            ed.append((int(x[1])-1,int(x[2]),x[3] or x[5],x[4]))
        if 'error' in s:print(m,s);break
        if not ed:break
        ed=[e for e in ed if not e[3]] or ed
        f=d/(m+'.lean');L=f.read_text().split('\n')
        for l,c,old,new in sorted(ed,reverse=True):
            a,b=L[l][:c],L[l][c:]
            assert b.startswith(old) or b.replace('←','← ').startswith(old),(m,l,b,old)
            b=b[len(old):]
            if new:b=new+b
            elif re.match(r'\s*,\s*',b):b=re.sub(r'^\s*,\s*','',b)
            elif re.search(r',\s*$',a):a=re.sub(r',\s*$','',a)
            elif not a.strip() and L[l-1].rstrip().endswith(','):L[l-1]=re.sub(r',\s*$','',L[l-1])
            L[l]=a+b
        f.write_text('\n'.join(L))
    print(m,'left',s.count('warning'));print(s if s.count('warning') else '')
