# Plants faults in loom.js and in what the reference writes; for each, how many runs differ per part.
import sys,os,shutil,subprocess,re,concurrent.futures as cf
S=sys.argv[1]; W=S+'/w335'
# faults in loom.js: (id, old, new)
L={
'L01 number taken by a refused step':('if (this.work < work) return stop(','if (this.work < work) this.formed++; if (this.work < work) return stop('),
'L02 equal contents share a name (old rule)':('      const formation = ["formed", ++this.formed];\n','      const seen = (this.seen ??= new Map()); const kk = show(value); if (seen.has(kk)) { this.names.set(value, seen.get(kk)); return { value, formation: seen.get(kk) }; }\n      const formation = ["formed", ++this.formed]; seen.set(kk, formation);\n'),
'L03 numbers begin at 0':('["formed", ++this.formed]','["formed", this.formed++]'),
'L04 formed zero gets the canonical name':('      this.names.set(value, formation);','      if (value.kind === "natural" && value.value === 0n) this.names.set(value, ["canonical","natural-zero"]); else this.names.set(value, formation);'),
'L05 get gives a new name':('return plain(inside ? x.fields[Number(y.value)] : this.none);','return inside ? this.form({ ...x.fields[Number(y.value)] }) : plain(this.none);'),
'L06 wrong kind takes a number':(': plain(this.none);\n        case "sub"',': (this.formed++, plain(this.none));\n        case "sub"'),
'L07 zero of the pool by its label':('v.kind === "natural" && v.value === 0n ? ["canonical", "natural-zero"] : entry.label','entry.label'),
'L08 length does not form':('this.form(natural(BigInt(x.fields.length)))','plain(this.none)'),
'L09 built-in none named by a wrong word':('["builtin", "none"]','["builtin", "option"]'),
'L10 hold takes a number':('if (interrupt === "hold") return','if (interrupt === "hold") this.formed++; if (interrupt === "hold") return'),
'L11 numbers go up by 2':('["formed", ++this.formed]','["formed", this.formed += 2n]'),
'L12 equal to a pool value: its label':('      this.names.set(value, formation);','      this.names.set(value, formation); if (value.kind === "natural" && value.value === 7n) this.names.set(value, "seven");'),
}
# faults in what the reference writes (perl on its stdout)
R={
'R01 name one too high in one Commit':r's/("phase":"Commit"[^\n]*?"publication":\{[^\n]*?"reference":\["formed",)(\d+)/$1.($2+1)/e',
'R02 name one too high in one Stage':r's/("reference":\["formed",)(\d+)(\],"slots":\[[^\n]*?"phase":"Stage")|(\{"header":[^{}]*\{[^{}]*\},"phase":"Stage","reference":\["formed",)(\d+)/defined $4 ? $4.($5+1) : $1.($2+1).$3/e',
'R03 slots of a pair of formed values exchanged':r's/"slots":\[(\["formed",\d+\]),(\["formed",\d+\])\]/"slots":[$2,$1]/g',
'R04 `interned` is back':r's/"phase":"Stage",/"interned":false,"phase":"Stage",/',
'R05 operand name one too high':r's/("operands":\[\{[^\n]*?"reference":\["formed",)(\d+)/$1.($2+1)/e',
'R06 argument name one too high in a call':r's/("prepayment":\[\{[^\n]*?"reference":\["formed",)(\d+)/$1.($2+1)/e',
'R07 input name at entry':r's/("source":\{"binder":"[^"]*","handle":"[^"]*","reference":")/$1x/',
'R08 name in an argument of a failure line':r's/("argument_references":\[\["formed",)(\d+)/$1.($2+1)/e',
'R09 name in a let line':r's/("let_site"[^\n]*?"reference":\["formed",)(\d+)/$1.($2+1)/e',
'R10 obtained name in the projection':r's/("obtained_reference":\["formed",)(\d+)/$1.($2+1)/e',
'R11 all names one too high':r's/(\["formed",)(\d+)/$1.($2+1)/ge',
'R12 price one lower in one event':r's/("event_debit":\[)(\d\d+)/$1.($2-1)/e',
'R13 labels: refused without a message count':None,
}
R.pop('R13 labels: refused without a message count')
jobs=[]
for base in ('pg','fix'):
    for k,(a,b) in L.items():
        d=f'{W}/{base}-{k[:3]}'; shutil.rmtree(d,ignore_errors=True); shutil.copytree(f'{S}/{base}/playground',d+'/playground')
        for x in ('compiler','reference'): os.symlink(f'{S}/{base}/{x}',f'{d}/{x}')
        p=d+'/playground/loom.js'; t=open(p).read(); assert t.count(a)==1,(k,t.count(a)); open(p,'w').write(t.replace(a,b))
        jobs.append((base,k,d,f'{S}/new55/evaluator'))
    for k,rx in R.items():
        e=f'{W}/ev-{k[:3]}'
        open(e,'w').write(f"#!/usr/bin/perl\nuse strict; local $/; my $i=<STDIN>; my $t=\"{W}/in.$$\"; open(my $f,'>',$t); print $f $i; close $f;\nmy @a=map {{ (my $x=$_)=~s/'/'\\\\''/g; \"'$x'\" }} @ARGV; my $o=`{S}/new55/evaluator @a < $t`; my $c=$?>>8; unlink $t; $o =~ {rx}; print $o; exit $c;\n"); os.chmod(e,0o755)
        jobs.append((base,k,f'{S}/{base}',e))
def run(j):
    base,k,d,e=j
    p=subprocess.run(['node',d+'/playground/test/compare.mjs','--reference',e],capture_output=True,text=True)
    parts=re.findall(r'(\d+) starts, \d+ runs: \d+ agree, (\d+) differ',p.stdout)
    return base,k,p.returncode,[int(x[1]) for x in parts],p.stderr[:150]
with cf.ThreadPoolExecutor(3) as ex:
    for r in ex.map(run,jobs): print(*r,sep=' | ',flush=True)
