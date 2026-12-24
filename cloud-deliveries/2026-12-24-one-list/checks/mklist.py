import json,os,re
S=os.environ['S']; D=os.environ['REPO']+'/cloud-deliveries/2026-12-24-one-list'; p=json.load(open(D+'/plan.json'))
new={'21','22','23','p','q','r','s','t','u','v'}
def facts(d,n):
    t=open(f'{D}/{d}/{n}.patch',encoding='utf-8',errors='replace').read(); out=[]
    for c in re.split(r'(?m)^(?=diff --git )',t)[1:]:
        f=re.match(r'diff --git a/.* b/(.*)\n',c)[1]; a=len(re.findall(r'(?m)^\+(?!\+\+)',c)); b=len(re.findall(r'(?m)^-(?!--)',c))
        out.append((f,a,b,'new file mode' in c))
    return out
rows=[]
Q=json.load(open(S+'/my/questions.json'))
o=['# The one list','','Made from `plan.json` by a script; `apply.py` reads the same file. PROPOSED; nothing is installed.','',
'It begins on main at `9100b7f1` with the ten patches of last-form, `e3/01` to `e3/05` of proofs-joined and the freeze of edition 4. *Tree*: `git rev-parse HEAD^{tree}` after the patch, with a stand-in for the freeze and a yes to all. After the real freeze the trees are others; `apply.py` then compares file by file.','',
'**No two letters exclude each other.** What needs what is in the tables, and `apply.py` refuses a letter without the one it needs. Where one text must differ with another letter, there are two patches, and the script takes the right one (41 and 42, 49 to 60, 68 and 69). **Not to be installed beside this list:** `visitor/1` and `2` of guard-exit (22 and u have both, on the same lines); `with-allow/allow-21.patch` of for-visitors (its command isn\'t here).','',
'## The series: no question of the owner\'s','','| | Patch | SHA-256 | Tree after it | Who has seen it |','|---:|---|---|---|---|']
seen=lambda n:{'21':'for-visitors wrote it, read here','22':'script-and-names wrote it, read and attacked here; one test more is mine','23':'script-and-names wrote it, read here; two lists of digests are mine'}.get(n[:2],'read before (third-reader)'+('; fitted here to one other line in the README' if n[:2]=='13' else ''))
for i,r in enumerate(p['series'],1): o.append(f"| {i} | `series/{r['patch']}` | `{r['sha256']}` | `{r['tree']}` | {seen(r['patch'])} |")
o+=['','## The owner\'s questions','','a to o are the third reader\'s, unchanged. p to t were for-visitors\', u and v script-and-names\' patches 3 and 4. The same questions, joined into nine: [OWNER.md](OWNER.md).','','| Letter | What a visitor sees | The question | Lean | Needs |','|---|---|---|---|---|']
for k in p['letters']: s,q,l=Q[k]; o.append(f"| **{k}** | {s} | {q} | {l} | {', '.join(p['needs'].get(k,'')) or '–'} |")
o+=['','**If a letter gets a no, these fall with it:** '+'; '.join(f"{x}: {', '.join(z)}" for x in p['letters'] if (z:=[y for y in p['letters'] if x in (lambda c:[c:=c|{w for v in c for w in p['needs'].get(v,'')} for _ in range(4)][-1])({y}) and y!=x]))+'.','','## The patches that hang on them, in this order','','| | Patch | SHA-256 | With | Without | Tree after it |','|---:|---|---|---|---|---|']
for i,r in enumerate(p['owner'],len(p['series'])+1): o.append(f"| {i} | `owner/{r['patch']}` | `{r['sha256']}` | {', '.join(r['with'])} | {', '.join(r['without']) or '–'} | "+(f"`{r['tree']}`" if 'tree' in r else 'not used when all are yes')+' |')
o+=['',f"**{p['choices']:,} choices** are allowed by the needs. A patch does the same to a file whatever the other files are, so I took each of the {len(p['files'])} files through every choice that matters to it: {sum(len(f['is']) for f in p['files'].values())} states, no patch refused. `plan.json` holds what each file must be; `apply.py` compares them at the end.",'','## Which numbers and digests change with the new ones','','| Patch | Lists of theorems and digests | Faults that the checks plant | Files |','|---|---|---|---|']
rowsn=[('series',r['patch']) for r in p['series'][-3:]]+[('owner',r['patch']) for r in p['owner'][-8:]]
for d,n in rowsn:
    F=facts(d,n); lists=[f"`{f.replace('reference/lean/','')}` +{a}"+(f' −{b}' if b else '') for f,a,b,_ in F if re.search(r'(fingerprints|statements|beside|edition3)\.txt$',f)]
    t=open(f'{D}/{d}/{n}.patch',encoding='utf-8',errors='replace').read(); c=[x for x in re.split(r'(?m)^(?=diff --git )',t) if x.startswith('diff --git a/reference/lean/E4-shelf/checks/check.py')]; fl=len(re.findall(r'(?m)^\+    \("',c[0])) if c else 0
    o.append(f"| `{n}` | {'; '.join(lists) or '–'} | {fl or '–'} | {len(F)}, of these {sum(x[3] for x in F)} new, {sum(x[3] and x[0].endswith('.lean') for x in F)} in Lean |")
o+=['','Of the new ones only `23-names` changes `E4/checks/edition3.txt`, the digests of edition 3\'s files. **Whoever changes a file of `reference/lean/E3` after it has to read what changed and write that list anew** (`edition3.py --write`). No old line of a list of fingerprints or statements changes with any of the new patches: these lists only grow.','']
open(D+'/LIST.md','w',encoding='utf-8',newline='\n').write('\n'.join(o))
