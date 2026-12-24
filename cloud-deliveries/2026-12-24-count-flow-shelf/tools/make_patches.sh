#!/bin/bash
# make_patches.sh BASE_REPO REF N OUT: the shelf patches on REF, whose shelf has N programs
set -e; R=$1; REF=$2; N=$3; OUT=$4; S=$(dirname $(dirname $(realpath $0))); W=$(mktemp -d); git clone -q $R $W/r 2>/dev/null; cd $W/r; git config user.name Claude; git config user.email noreply@anthropic.com; git checkout -q -B p $REF; mkdir -p $OUT
X=examples; H=$R/examples
python3 - $H $X <<'P'
import sys,re
s=open("examples/run.py").read(); h=open(sys.argv[1]+"/run.py").read()
for a,b in (("'input':custom.name if custom else answer['input'],","'input':custom.name if custom else Path(answer['input']).name,"),("label=name+'-'+('practice' if custom else answer['input'].split('.')[0])","label=name.replace('/','-')+'-'+('practice' if custom else Path(answer['input']).stem)"),("(a.records/(row['name']+'-'+inp.stem","(a.records/(row['name'].replace('/','-')+'-'+inp.stem")):
    assert s.count(a)==1 and h.count(b)==1; s=s.replace(a,b)
open("examples/run.py","w").write(s)
P
cp -r $H/10-pell-least-solution/edition-4 $X/10-pell-least-solution/; rm $X/10-pell-least-solution/edition-4/answers.json; cp $H/10-pell-least-solution/{README.md,d-109.json} $X/10-pell-least-solution/
sed -i "s/It runs $N programs with two inputs each and prints $((2*N)) lines like these:/It runs $N programs with two inputs each, one of them in a second form for edition 4, and prints $((2*N+2)) lines like these:/" $X/README.md; grep -q "prints $((2*N+2)) lines" $X/README.md
echo '{"name":"10-pell-least-solution/edition-4","kind":"pell","profile":"a4-pair"}' | python3 -B $S/tools/seal_shelf.py $X $S/loom-linux/evaluator >/dev/null
git add -A; git commit -qm "Put the program for edition 4 beside program 10"; git diff --binary HEAD~1 > $OUT/01-second-program-for-10.patch
cp -r $H/18-primes-below $X/; rm $X/18-primes-below/answers.json $X/18-primes-below/edition-3/answers.json
python3 - $N <<'P'
import sys,re; N=int(sys.argv[1]); p="examples/README.md"; s=open(p).read()
s=s.replace(f"It runs {N} programs with two inputs each, one of them in a second form for edition 4, and prints {2*N+2} lines",f"It runs {N+1} programs with two inputs each, two of them in a second form for the other edition, and prints {2*N+6} lines")
rows=[l for l in s.split("\n") if re.match(r"\| \[\d\d-",l)]; last=rows[-1]
s=s.replace(last+"\n",last+"\n| [18-primes-below](18-primes-below/README.md) | how many primes are below N, by a sieve in one long number, in edition 4 |\n")
n=0
for a,b in (("except 07, 14, 15 and the `one-by-one` of 17","except 07, 14, 15, 18 and the `one-by-one` of 17"),("except 07, 14 and 15.","except 07, 14, 15 and 18.")): n+=s.count(a); s=s.replace(a,b)
assert n==1 and f"{2*N+6} lines" in s,n; open(p,"w").write(s)
P
printf '%s\n' '{"name":"18-primes-below","kind":"value","profile":"a4-pair"}' '{"name":"18-primes-below/edition-3","kind":"value"}' | python3 -B $S/tools/seal_shelf.py $X $S/loom-linux/evaluator >/dev/null
git add -A; git commit -qm "Add program 18, how many primes are below N"; git diff --binary HEAD~1 > $OUT/02-primes-below.patch
if [ "$N" = 17 ]; then python3 - $S/read/front.md <<'P'
import sys; p="examples/README.md"; s=open(p).read(); i=s.index("## What an answer"); open(p,"w").write(open(sys.argv[1]).read().rstrip()+"\n\n"+s[i:])
P
git add -A; git commit -qm "Front page of the shelf by what a visitor wants to see"; git diff --binary HEAD~1 > $OUT/03-front-page.patch; fi
python3 -B examples/run.py all --evaluator $S/loom-linux/evaluator > $OUT/../all-$N.txt; echo "$N: exit $?, $(grep -c MATCH $OUT/../all-$N.txt) MATCH of $(wc -l < $OUT/../all-$N.txt)"; echo $W/r
