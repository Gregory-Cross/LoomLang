"""Take the powershell blocks and the table commands of WINDOWS.md as they are shown; only: \\ to /, C:/LoomBuild to a scratch folder, UTF8 to utf8BOM, py -3 through a function. Writes one script."""
import re,sys
page,out,scratch,ev=sys.argv[1:5]
t=open(page,encoding='utf-8').read()
blocks=re.findall(r'```powershell\n(.*?)```',t,re.S)
def fix(s): return s.replace('C:\\LoomBuild\\evaluator\\evaluator.exe',ev).replace('C:\\LoomBuild',scratch).replace('\\','/').replace('-Encoding UTF8','-Encoding utf8BOM')
rows=[]
for l in t.splitlines():
    m=re.match(r'\| (\d+) \| (.*?) \| (.*) \|$',l)
    if m:
        cells=re.split(r'(?<!\\)\|',l)[1:-1]
        rows.append((int(m[1]),fix(cells[1].strip().strip('`').replace('\\|','|')),cells[2].strip()))
o=['$ErrorActionPreference="Continue"','function py { $x=@($args | Select-Object -Skip 1); python3 -B @x }',f'New-Item -ItemType Directory -Force {scratch} | Out-Null']
for b in blocks: o+=['"### block"',fix(b)]
for n,c,e in rows:
    if n==9: continue
    o+=[f'"### {n}"',c]
back=re.search(r'Back: `(.*?)`',t)[1]
o+=['"### back"',fix(back),'git status --short','"### names"','foreach($n in "Sheet","sheet"){ (Get-Command $n).CommandType }','(Get-Alias).Name -contains "sheet"']
open(out,'w',encoding='utf-8').write('\n'.join(o)+'\n')
