"""plant.py REPO PAGE_DIR EVALUATOR DRAFT_DIR : each planted fault alone must make check.py fail."""
import sys,shutil,subprocess,tempfile,re,json,concurrent.futures as F
from pathlib import Path
repo,page,ev,draft=sys.argv[1:]; H=Path(__file__).parent
def dg(d):   # put the digest of a changed companion right, so that only the planted fault is left
    import hashlib; p=d/'EDITION.md'; t=p.read_text(encoding='utf8')
    for n in('MEMBERS.md','DIVISION-PRICE.md','descriptor.json'): t=re.sub(r'(E4/%s`\]\([^)]*\) \| `)[0-9a-f]{64}'%re.escape(n),lambda m:m.group(1)+hashlib.sha256((d/n).read_bytes()).hexdigest(),t)
    p.write_text(t,encoding='utf8')
P=[('quote of E3 changed','EDITION.md','"Binary Add, Sub and Compare wait','"Binary Add, Sub or Compare wait'),
('MEMBERS changed, digest not','MEMBERS.md','The admitted','the admitted') ,
('digest of E3','EDITION.md','08ea4aaf','08ea4aae'),
('sentence of E3 copied','EDITION.md','## E4-d','Exact arithmetic only. A dangling mapping is malformed. An absent definition or site is unknown and it stays so. Tests stay.\n\nA valid site need never be reached. Count every path, including identical label paths through repeated slots.\n\n## E4-d'),
('gamma of mul on the page','EDITION.md','| 8p | 2(ab+R) |','| 8p | 2(ab+R)+1 |'),
('R of or on the page','EDITION.md','| two numbers | m | bits(2(a+b+2)) | 4p | R+1 (Q1)','| two numbers | a | bits(2(a+b+2)) | 4p | R+1 (Q1)'),
('S on the page','EDITION.md','set {a+b−1, a+b}','set {a+b−1, m}'),
('range on the page','EDITION.md','y to a−1, `copy`; none if y ≥ a','y to a−1, `copy`; none if y > a'),
('open word left','EDITION.md','(Q3)','(OWNER UNDECIDED)'),
('dead anchor','MEMBERS.md','<a id="t-stop"></a>','<a id="t-stopp"></a>'),
('descriptor: price of short','descriptor.json','"gamma":"2*R"','"gamma":"2*R+1"'),
('descriptor: S of xor','descriptor.json','["a!=b","set","m"],["else","interval","1","max(1,a-1)"]','["a!=b","set","m"],["else","interval","1","a"]'),
('descriptor: S of funded','descriptor.json','["else","interval","5","R"]','["else","interval","4","R"]'),
('descriptor: range subtract','descriptor.json','"if":"x//y>0"','"if":"x//y>1"'),
('descriptor: far shift','descriptor.json','"if":"y<a"','"if":"y<=a"')]
def go(p):
    n,f,a,b=p; d=Path(tempfile.mkdtemp())/'E4'; shutil.copytree(page,d); t=(d/f).read_text(encoding='utf8')
    if n.startswith('MEMBERS changed'): t2=t+' '
    else:
        if a not in t: return n,'CAN\'T BE PLANTED'
        t2=t.replace(a,b)
    (d/f).write_text(t2,encoding='utf8')
    if 'digest not' not in n and f!='EDITION.md': dg(d)
    r=subprocess.run([sys.executable,str(H/'check.py'),repo,str(d),ev,draft],capture_output=True,text=True,env=dict(__import__('os').environ,FAST='1'))
    return n,('seen: ' if r.returncode==1 else 'NOT SEEN ')+(r.stdout.strip().split('\n') or [''])[-1][:110]
with F.ThreadPoolExecutor(4) as x: R=list(x.map(go,P))
for n,s in R: print(n,'|',s)
print(sum(s.startswith('seen') for n,s in R),'of',len(R),'seen')
