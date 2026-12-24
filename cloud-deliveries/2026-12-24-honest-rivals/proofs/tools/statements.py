"""Writes STATEMENTS.md; every Lean text in it is cut out of the staged sources, none is typed. usage: statements.py LEANTREE PINS OUT"""
import sys
from pathlib import Path
t=Path(sys.argv[1]);pins=Path(sys.argv[2]);out=Path(sys.argv[3])
def cut(f,start,proof=False):
    s=(t/f if type(f) is str else f).read_text();assert s.count('\n'+start)==1,(f,start,s.count('\n'+start))
    r=s[s.index('\n'+start)+1:].split('\n');k=[r[0]]
    for l in r[1:]:
        if l and l[0] not in ' \t|' and not l.startswith('deriving') and l!='':break
        if l=='' and not proof:break
        k.append(l)
    r='\n'.join(k).rstrip()
    if start.startswith('theorem'):r=r[:r.index(':= by')].rstrip() if ':= by' in r else r[:r.rindex(':=')].rstrip()
    return r
W='E4-shelf/Network.lean';P='E4-shelf/Permutation.lean';I='E4-shelf/NetInput.lean';M='E4-shelf/NetMain.lean';C='E4-shelf/NetComplete.lean';R='E3/LoomE3/Run.lean'
o=[]
def put(text,*cuts):o.append(text);o.append('```lean\n'+'\n'.join(cut(*c) for c in cuts)+'\n```') if cuts else None
put('''# What the proofs of B say

Every Lean text below is cut from the staged files by `tools/statements.py`. Words of `Net600` (mathematics) and `LoomE4.Net600` (program) are B's; the words of a run come from the base tree. In the theorems about the program, `Cmp`, `valid`, `run`, `SortedN`, `inputBits` and `binary` are the ones of `Net600`.

## 1. A run that says yes or no is right''')
put('`NetMain.lean`. Take any run of the program with any input value, any allowance and any planned interruption. If it returned `yes` or `no j`, then the input was the question of a valid network, and the answer is right.',(M,'theorem check_run_sound'))
put('''- **A yes means**: for every list of n natural numbers, not only of zeros and ones, the network returns a rearrangement of that list, and it is in ascending order.
- **A no means**: j < 2^n, and the network does not sort the list whose place i is binary digit i of j.
- **Assumed**: only that the run exists and returned one of the two values. No bound on n (0 and 1 included), none on the allowance, no assumption on the input's shape: shape and validity are concluded.

## 2. Every valid network gets one of the two answers''')
put('`NetComplete.lean`. For every valid network there is a price p; with every allowance of at least p an uninterrupted run returns the right answer, and with every smaller one it is cut.',(C,'theorem typed_returns'))
put('''- **Assumed**: the network is valid. **Not said**: how large p is; no formula or bound for it is proved.

## 3. Nothing else gets an answer about sorting''')
put('`NetComplete.lean`. If the input is not the question of a valid network, no run returns yes or no. It does not say what is returned instead.',(C,'theorem malformed_no_claim'))
put('## 4. The zero-one theorem')
put('`Network.lean`. A network leaves every list of n naturals in order exactly if it does so for the lists of zeros and ones. It asks for no validity: `step` is defined for all pairs, also for i > j and for places outside the list.',(W,'theorem zeroOne'))
put('## 5. Rearrangement and order')
put('`Permutation.lean`. A valid network only rearranges its input; "each neighbour pair in order" is the same as "every pair in order".',(P,'theorem run_perm'),(P,'theorem sorted_pairwise'))
put('The packed calculation: if the columns hold all inputs, the mask is 0 exactly if the network sorts every list of naturals; each digit 1 of the mask names a list of zeros and ones that is not sorted.',(P,'theorem badAll_zero_iff_sorting'),(W,'theorem badAll_setbit_witness'))
put('## 6. The program passes the entry checks')
o.append('`NetMain.lean`: `program.admitted = true` and `program.screened = true`, so with admitted inputs no run ends `malformed` (base tree).')
put('''
## Both directions

**Does a sorting network always get its yes with enough allowance? Yes**, but B does not write it as a theorem. It follows from 2: the answer returned is right, and for a sorting network a no would be wrong. I proved it in `Pins.lean`, with the same for no, that a question has only one reading, and that a run on a valid question returns nothing but these two:''',(pins,'theorem yes_iff'),(pins,'theorem no_iff'),(pins,'theorem question_inj'),(pins,'theorem only_two'))
put('''(`after` is this file's copy of `run`.)

## Price

**No theorem.** Only "some price exists" (2). The allowance in n and the number of comparators in B's `measurement/ALLOWANCE-HAND.md` is an argument by hand; I did not check it.

## Other endings

- Returned `truth.0(<>)` (`invalid`), or any other value: by `only_two`, only inputs that are not a valid question can end so. No theorem says that they do get `truth.0`; five such inputs did when I ran the model.
- `cut` (allowance too small), `interrupted`: no answer about the network.
- `failed`, `malformed`: never at a sufficient price on a valid question, by 2.
- A real machine that runs out of time or memory lies outside the model: again no answer.

## The words of the mathematics
''')
for d,f,s in [('A comparator is a pair of wire numbers.',W,'abbrev Cmp'),
 ('**Valid**: each pair (i,j) has i < j < n. So the orientation is fixed: a pair (j,i) that would put the larger number first is not valid and gets no answer.',W,'def valid ('),
 ('Place i of a list; 0 outside it.',W,'def read'),
 ('One comparator: the smaller of the two numbers goes to place i, the larger to place j; both are read before either is written.',W,'def step ('),
 ('The comparators one after another in written order.',W,'def run '),
 ('No number is larger than its right neighbour.',W,'def SortedN'),
 ('Every number is 0 or 1.',W,'def binary ('),
 ('The network leaves every list of n naturals in order. (Rearrangement is not part of this word; `run_perm` adds it.)',W,'def sorts'),
 ('Binary digit j of x, as 0 or 1.',W,'def bit '),
 ('The input with number j: wire i gets binary digit i of j.',W,'def inputBits')]:put(d,(f,s))
put('The same network on whole numbers digit by digit (and for the smaller, or for the larger), what the first columns must hold, the size bound, and the mask of violations.',(W,'def stepPacked'),(W,'def runPacked'),(W,'def bitAt ('),(W,'def initial'),(W,'def bounded'),(W,'def badAll'))
o.append('`List.Perm` and `List.Pairwise` are those of Lean\'s own library.\n\n## The words of the program\'s side\n')
put('The question is the pair (n, tuple of comparators); each comparator is a pair of naturals. Yes is `sorting.0(<>)`, no is `sorting.1(j)`, invalid is `truth.0(<>)`.',*[(I,'def '+x) for x in('cmpVal','netVal','question','yes','no ','invalid')])
o.append('`program` (`NetProgram.lean`) is the delivered `measurement/program.json`: see RESULT.md.\n\n## The words of a run (base tree, edition 3 text taken over by edition 4)\n')
put('The run starts at the entry with the input and the allowance, goes on step by step, and ends with an outcome. `step` pays each event from the two balances, in the prices of edition 4.',*[(R,x) for x in('structure Pair','inductive End','structure Outcome','def step','inductive Reach','def Ends','def start','def Runs')])
put('`Returns P x v p`: with an allowance that covers p every uninterrupted run returns v and pays exactly p; with a smaller one it is cut.',('E3/LoomE3/Refused.lean','def Behaves'),('E3/LoomE3/Rules.lean','abbrev Returns'))
o.append('`plan`, `pay` and the prices (`Run.lean`, `Price.lean` of the base) are the edition\'s own text and are not repeated here.')
out.write_text('\n\n'.join(x.strip('\n') for x in o)+'\n')
