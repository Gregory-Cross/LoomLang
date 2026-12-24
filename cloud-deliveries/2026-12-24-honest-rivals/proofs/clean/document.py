import re,sys
from pathlib import Path
d=Path(sys.argv[1])
HEAD={
'Program':'''The program of `examples/18-sorting-network`, as `Check.lean` compares it with that file. Definitions are numbered by place, and a
variable by its distance to the innermost binder. What each one returns, for a network of n wires, with N = 2^n:

 0 eqResult  1 if an order is "equal", else 0          9 step    one comparator: and, or of two columns
 1 ltResult  1 if an order is "less", else 0          10 valid   1 if all comparators from the k-th on are (i, j) with i < j < n
 2 eq        1 if two numbers are equal, else 0       11 apply   all comparators from the k-th on
 3 lt        1 if one is less than the other, else 0  12 bad     the mask of the inputs with a wrong neighbour pair
 4 repeat    a pattern of digits, repeated up to N    13 find    the place of a digit 1
 5 column    the N values of one wire as one number   14 answer  yes, or no with a place of the mask
 6 build     the columns of all wires                 15 run     the whole calculation for a valid network
 7 at        the i-th column                          16 check   the entry: looks at the shape, then valid, then run
 8 put       the columns with the i-th one replaced''',
'Zeros':'''Comparator networks on lists of naturals, without Loom. A network that sorts all lists of zeros and ones sorts all lists (`zeroOne`).
And the same network works on 2^n inputs at once, if wire i holds a number whose digit j is the value of wire i in input j.''',
'Rearranged':'A valid network only rearranges its input, and neighbours in order means all in order.',
'Columns':'The first columns: digit j of column i is digit i of j. Each is made from a short pattern by doubling.',
'Search':'Finding a digit 1 in a number with 2^k digits, by halving.',
'Steps':'What the definitions 2 to 9 of the program return.',
'Input':'The question as a value, the answers, and the check of the input: definition 10 says 1 only for a valid network.',
'Run':'What the definitions 10 to 15 return for a valid network: the mathematics of `Zeros`, `Columns` and `Search`.',
'Sound':'The first theorem on runs: whoever gets a yes or a no can trust it.',
'Answered':'The other direction: every valid network gets an answer, and nothing else does.'}
DOC={
'Zeros':{'abbrev Cmp':'A comparator (i, j): the smaller value goes to wire i, the larger to wire j.','def valid':'All comparators are (i, j) with i < j < n.','def read':'The value at place i, and 0 beyond the end.','def step ':'One comparator; both values are read first.','def run ':'The comparators in their order.',
 'def stepPacked':'One comparator on columns: `and` is the smaller of two digits, `or` the larger.','def runPacked':'All comparators on columns.','def SortedN':'No value is larger than the next one.','def binary':'Only zeros and ones.','def sorts':'The network puts every list of n naturals in order.',
 'def threshold':'1 for the numbers above t.','def bit ':'Digit j of x.','def bitAt':'Input j out of the columns.','def inputBits':'Input j: wire i has digit i of j.','def initial':'The columns hold all 2^n inputs.','def encode':'The number of an input.','theorem encode_lt':None,
 'def bad ':'The inputs with a wrong neighbour pair, as one number.','def bounded':'No column has a digit at place m or above.','def badAll':'`bad` as the program calculates it: a and not b, for m places.','theorem packed_run_bit':'Digit by digit the packed run is the plain one.','theorem inputBits_encode':'Every list of zeros and ones is one of the inputs.'},
'Columns':{'def Column':'v holds digit i of each j < a, at place j.','def repeatMask':'The pattern of the first `span` places, repeated up to place n. For powers of two.','def makeColumn':'Column i of n: 2^i zeros, 2^i ones, and so on.'},
'Search':{'def findMask':'lo plus the place of a digit 1 of `mask`: in the lower half if there is one, else in the upper.'},
'Steps':{'def ebit':'What definition 2 returns.','def lbit':'What definition 3 returns.','theorem guard_nat':'The form of every branch in the program: a number is compared with 1.','def linked':'A list as pairs in pairs.','def starts':'The columns before the first comparator.','theorem ev_loc':None},
'Input':{'def cmpVal':'A comparator as a value.','def netVal':'A network as a value.','def question':'The input of the program: the pair of n and the network.','def yes':'sorting.0(⟨⟩): it sorts everything.','def no ':'sorting.1(j): input j comes out unsorted.','def invalid':'truth.0(⟨⟩): not a question.'},
'Sound':{'theorem check_extract':'If the program returned anything but `none` and `invalid`, the input was a question on a valid network.','theorem result_sound':'On a valid network the calculation returns the right answer.',
 'theorem check_run_sound':'Whatever the input, the allowance and the interruption: if a run returned yes or no, then the input was a question on a valid network,\nand a yes means that all lists of n naturals come out sorted, a no j that input j doesn\'t.',
 'theorem admitted':'The program passes the checks before entry.'},
'Answered':{'theorem typed_returns':'Every valid network has a price from which on an uninterrupted run returns the right one of the two answers. No formula for the price.','theorem malformed_no_claim':'Any other input gets neither yes nor no.'}}
for m in HEAD:
    f=d/(m+'.lean');t=f.read_text()
    if '/-\n' in t.split('namespace')[0]:continue
    t=t.replace('namespace LoomE4.Network\n','/-\n'+HEAD[m]+'\n-/\nnamespace LoomE4.Network\n\n',1).replace('/-\nnamespace','/-\nnamespace')
    t=re.sub(r'\nnamespace LoomE4.Network\n\n\n+','\nnamespace LoomE4.Network\n\n',t)
    for k,v in DOC.get(m,{}).items():
        if not v:continue
        assert t.count('\n'+k)>=1,(m,k)
        i=t.index('\n'+k)+1;assert t[max(0,i-4):i]!='-/\n',(m,k)
        t=t[:i]+'/-- '+v+' -/\n'+t[i:]
    if m=='Zeros':
        t=t.replace('/-- Threshold at the smaller member of an adjacent inversion gives a binary inversion. -/','/-- Zeros and ones are enough. If two neighbours come out as u > v, take the threshold v: that input of zeros and ones comes out as 1, 0. -/')
        t=t.replace('/-- Any reported packed inversion gives a genuine binary-input failure. -/','/-- A digit j where the packed run is out of order names an input that the network leaves unsorted. -/')
        t=t.replace('/-- A one occurs exactly in columns where the adjacent low/high outputs are 1,0. -/','/-- 1 exactly where a has 1 and b has 0. -/')
        t=re.sub(r'/-- A zero aggregate mask.*?-/','/-- The mask is 0 exactly if the network sorts every list of naturals. -/',t,flags=re.S)
        t=re.sub(r'/-- The frozen source masks.*?-/','/-- The program has no "and not": it takes `and` with the other digits of m ones. -/',t,flags=re.S)
        t=re.sub(r'/-- Any j whose bit is set.*?-/','/-- Every digit 1 of the mask names an input that comes out unsorted. -/',t,flags=re.S)
    if m=='Rearranged':t=re.sub(r'/-- Valid compare-exchange.*?-/','/-- For a valid network the mask is 0 exactly if every list comes out rearranged and in order. -/',t,flags=re.S)
    t=t.replace('simp []','simp')
    # one blank line before each documented or multi-line declaration, and before the end
    t=re.sub(r'([^\n])\n(end LoomE4\.Network)',r'\1\n\n\2',t);t=re.sub(r'(?<=[^\n])\n(/-- )',r'\n\n\1',t);t=re.sub(r'\n{3,}','\n\n',t)
    out=[];L=t.split('\n')
    for i,l in enumerate(L):
        if m not in('Program',) and re.match(r'(theorem|def) ',l) and out and out[-1].startswith((' ','decreasing')) :out.append('')
        out.append(l)
    f.write_text('\n'.join(out))
t=(d/'Meaning.lean').read_text()
t=t.replace('namespace LoomE4.Network\n','namespace LoomE4.Network\n',1);(d/'Meaning.lean').write_text(t)
