"""final.py: base-all, then every new patch as delivered, each with its mends, one commit each, on branch final of lf."""
import os,re,subprocess,sys
S=os.environ['S']; os.chdir(S+'/lf'); P=S+'/in/for-visitors'; Q=S+'/in/script-and-names/patches'
def g(*a,ok=True):
    r=subprocess.run(['git','-c','apply.whitespace=nowarn','-c','core.whitespace=-trailing-space',*a],capture_output=True,text=True)
    if ok and r.returncode: sys.exit(' '.join(a)+r.stderr)
    return r
def rep(f,a,b):
    t=open(f,encoding='utf-8',newline='').read(); assert t.count(a)==1,(f,t.count(a),a); open(f,'w',encoding='utf-8',newline='').write(t.replace(a,b))
def put(f,name,fix=None,mend=None):
    r=g('apply','--index','--3way',f,ok=False); u=g('diff','--name-only','--diff-filter=U').stdout.split()
    if r.returncode and not u or u and not fix: sys.exit(f'{f} {u} {r.stderr}')
    if u: fix(u)
    g('add','-A'); g('commit','--allow-empty','-qm',name+' AS DELIVERED')
    if mend: mend(); g('add','-A'); g('commit','--allow-empty','-qm',name+' MENDS')
def names(u): subprocess.run([sys.executable,'-B','reference/lean/E4/checks/edition3.py','--write'],check=True,capture_output=True)
def page(u):
    t=open(u[0],encoding='utf-8').read(); m=re.search(r'<<<<<<< ours\n(.*?)=======\n(.*?)>>>>>>> theirs\n',t,re.S)
    a=m[1].replace('HERE / "solutions/EuclidProof.lean"','HERE / "solutions/EuclidProof.lean", HERE / "AgainProof.lean"'); assert a!=m[1]; open(u[0],'w',encoding='utf-8').write(t[:m.start()]+a+t[m.end():])
N='docs/start/NEGATIVE.md'; V='docs/start/PROVE.md'; X='examples/21-colours/README.md'; C='docs/start/check_pages.py'
def mp():
    rep(N,'you copy the file and change only its first definition, `main`.','you copy the file and write your own `main`.')
    rep(N,'`three` and `ten` belong to this `main` only. Add your own numbers to the pool.','`three` and `ten` belong to this `main` only, and `three` is also the input, under `admissions`. Add your own numbers to the pool. A longer run needs a larger `grant`.')
    rep(N,'`prim` operations on a signed number give none as well.','`prim` operations on a signed number give none as well. But `fromNat` of a number that has a sign already gives a wrong value, not none.')
    rep(N,'If you do, nine of them take it for 0, but `compare` says that it is less than 0.','If you do, those that take a signed number take it for 0, but `compare` says that it is less than 0.')
    rep(N,'It costs more than plain numbers, for an addition up to about three times as much.','It mostly costs more than plain numbers: an `add` up to about four times as much work, a `subtract` or a `dividePositive` up to about five times. Construction can grow more.')
    rep(N,'in every program that has these ten definitions unchanged, wherever they stand in it.','in every program that has these ten definitions unchanged, with their pool entries and the line `declarations`, wherever they stand in it.')
def mq():
    rep(V,'And if d divides a and b − a, does it divide b?','And if a is less than b, and d divides a and b − a, does it divide b?')
    rep(V,'a proof that it is smaller (`by omega`), and the two numbers that have it.','a proof that it is smaller (`by omega`), the two numbers that have it, and `rfl`.')
    rep(V,'the statement is the one above, and `#print axioms` names no `sorryAx`.','the statement is the one above, and `#print axioms` names none but the three usual ones. The statement says nothing about a run that is stopped; that enough allowance exists is the theorem `enough` there.')
def mr():
    rep('docs/start/LONG-LOOPS.md','With entries of 40 digits it is 750 and more.','With entries of 40 decimal digits, which are about 130 binary ones, it is about 740 and more.')
    rep('examples/02-larger-number/README.md','The answer is still 6, but the price is another one: 6 more than it would be, because comparing two numbers costs extra if both have the same number of binary digits.','The answer is still 6, for 40 work. Of these, 6 are extra, because comparing two numbers costs more if both have the same number of binary digits.')
    rep(C,'said("6 more than it would be", mine, f"{want} work")','said("40 work. Of these, 6 are extra", mine, f"{want} work")')
def ms():
    rep(X,"For wrong evidence it was enough as well in all our runs, but that isn't proved.","For wrong evidence it need not be enough: with a first row of four thousand binary digits the ten countries run out of it.")
    rep('reference/lean/E4-shelf/README.md','Not proved: that it covers a run on wrong evidence.','It does not cover every run on wrong evidence: ten points with a first row of 4000 binary digits cost more.')
    rep('reference/lean/E4/THEOREMS.md','**Not proved:** that it is enough for wrong evidence too, and which fault','For wrong evidence it need not be enough: ten points with a first row of 4000 binary digits cost more. **Not proved:** which fault')
    rep(C,'        if page.endswith("/RUN.md"):','''        if page.endswith("21-colours/README.md") and "How much to allow" in text[page]:   # enough for the evidence of the page, not for a row that is far too long
            for more, says in ((0, "Result: 1"), (1 << 4000, "Stopped: construction ran out")):
                d = json.loads((here / "examples/21-colours/input-1.json").read_text(encoding="utf-8")); d["data"][2][0] |= more; d["grant"] = {"W": 56013, "C": 3797}
                (here / "my-input.json").write_text(json.dumps(d), encoding="utf-8"); said("| 10, 4 | 56013 | 3797 |", type_in("python3 examples/run.py 21-colours --input my-input.json"), says)
        if page.endswith("/RUN.md"):''')
def mv():
    rep(V,'Then `run_before` turns a run of the new program into one of the old, with the same input, allowance, value and price, and the old theorem does the rest:','Then `run_before` turns a run of the new program that returned a value into one of the old that nobody interrupts, with the same input, allowance, value and price, and the old theorem does the rest:')
    rep(V,'on the left the old one with its calls already moved to the new places, on the right the new one. Look for the first place where they part.','on the left the old one with its calls already moved to the new places, on the right what the new one has at those places, in the old order. Look for the first place where they part.')
    rep(V,'Both are in [Renamed.lean](../../reference/lean/E3/LoomE3/Renamed.lean).','Both are in [Renamed.lean](../../reference/lean/E3/LoomE3/Renamed.lean). For a proof of your own, compile the old one first, so that the new one can import it: `lean -o .check/NameProof.olean NameProof.lean`, where `Name` stands for yours.')
    rep(V,'A new definition can break a rule for files, and then nothing runs.','A new definition can break a rule for files, and so can a choice that gets another number of cases with its new name. Then nothing runs.')
O='docs/start/COMPILE.md'
def mv2(): rep('docs/start/prove/check_page.py','        check(p.returncode and "unsolved goals" in p.stdout, f"AgainProof.lean passes with {what}", p.stdout)\n','        check(p.returncode and "unsolved goals" in p.stdout, f"AgainProof.lean passes with {what}", p.stdout)\n    p = subprocess.run(["bash", "-c", setup + "LEAN_PATH=$PWD/.check/again:$LEAN_PATH lean .check/Compare.lean"], cwd=HERE, capture_output=True, text=True, encoding="utf-8")   # the one with another number is still there\n    check(p.returncode and "another one than that of the file" in p.stdout, "prepare.py lets another program pass", p.stdout)\n')
def mu():
    rep(O,'on the 843 starts of','on the 895 starts of'); rep(O,'the same 124 of them','the same 127 of them'); rep(O,'compiled the other 719. Of these, 650 gave','compiled the other 768. Of these, 699 gave')
    rep(O,'a stop because the allowance ran out, or a refusal before the run','a stop because the allowance ran out or because the start orders one, or a refusal before the run')
    rep(O,'What it wrote agrees so far, and that is all. ','But for a guard, what it wrote agrees so far, and that is all. ')
    rep(O,'too many calls were open at once, and how many fit depends on your compiler','too many calls were open at once, and how many fit depends on your compiler. Then the last line differs, and the lines before it agree')
def m2():
    rep('compiler/linux_compile_test.py','("ends early with exit 0", "DIFFERENT", (one + good,), (one,)),','("ends early with exit 0", "DIFFERENT", (one + good,), (one,)), ("a whole record, and then another", "DIFFERENT", (one + good,), (one + good + good,)),')
def m3():
    import shutil; shutil.copy(S+'/my/e3-fingerprints.txt','reference/lean/E3/checks/fingerprints.txt'); names(0)
import json
start=[l.split()[0] for l in g('log','--format=%H %s','base-all').stdout.splitlines() if l.endswith(' 20-enters')][0]; g('checkout','-q','-B','final',start)
put(P+'/series/21-roughly-how-many.patch','21-roughly-how-many'); put(Q+'/1-linux-compile.patch','22-more-compilers',mend=m2); put(Q+'/2-names.patch','23-names',names,m3)
pl=json.load(open(S+'/in/third-reader/plan.json')); L=set(pl['letters'])
for r in pl['owner']:
    if set(r['with'])<=L and not r['without']: g('apply','--index',S+'/in/third-reader/owner/'+r['patch']+'.patch'); g('commit','-qm',r['patch'])

put(P+'/owner/p-negative-numbers.patch','p-negative-numbers',mend=mp); put(P+'/owner/q-euclid-exercise.patch','q-euclid-exercise',mend=mq); put(P+'/owner/r-two-price-sentences.patch','r-two-price-sentences',mend=mr)
put(P+'/owner/s-allowance-of-21.patch','s-allowance-of-21',mend=ms); put(P+'/owner/t-one-comparison-less.patch','t-one-comparison-less'); put(Q+'/3-owner-compile-page.patch','u-which-compiler',mend=mu); put(Q+'/4-owner-prove-page.patch','v-carry-over',page,lambda:(mv(),mv2()))
print(g('rev-parse','HEAD^{tree}').stdout.strip())
