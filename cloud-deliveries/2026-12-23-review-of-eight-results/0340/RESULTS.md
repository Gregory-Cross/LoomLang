# 0340 results

Written 2026-12-23T09:29:50Z. Set LOOM_EVAL (evaluator), LOOM_0340 (folder with the two programs), PYTHONPATH (this folder).

Evaluator SHA-256 0324e185f2ea7ce05f054ad5cf10a7c6f2bfb5d370c133f239f58e356b590e3f
c29e86b814f821dd0cdacc2e4420d3104fd2303141785e3398f009b1fb2fdf34  CHECKER.json
83b2c4863d043abe0d4a9e8f23c7ec4b70da24e7ab53e44b574632f198063e10  CONSTRUCTOR.json

## attack_model.py 0 and 1 (own interpreter; class, judge, answer, count; no DISAGREE line)
all n<=3	False	option.0(⟨⟩)	10131
all n<=3	False	truth.0(⟨⟩)	10762
all n<=3	True	truth.1(⟨⟩)	9
perm x partition	False	option.0(⟨⟩)	1378
perm x partition	False	truth.0(⟨⟩)	7364
perm x partition	True	truth.1(⟨⟩)	161
n=4 all words	False	option.0(⟨⟩)	10238
n=4 all words	False	truth.0(⟨⟩)	112
n=4 all words	True	truth.1(⟨⟩)	18
n=5 all words	False	option.0(⟨⟩)	33422
n=5 all words	False	truth.0(⟨⟩)	184
n=5 all words	True	truth.1(⟨⟩)	8

## attack_model.py mutants (one site of CHECKER.json changed)
panel 81 right 657 wrong
mutants 163 caught 117
46 survivors, each read by hand: none changes which inputs are accepted (see REVIEW.md)

## native_panel.py (real evaluator; each run equal to own interpreter in answer, W, C, events)
checker	all perms n<=3	option.0(⟨⟩)	10
checker	all perms n<=3	truth.0(⟨⟩)	6
checker	all perms n<=3	truth.1(⟨⟩)	7
checker	all perms n=4	option.0(⟨⟩)	40
checker	all perms n=4	truth.0(⟨⟩)	70
checker	all perms n=4	truth.1(⟨⟩)	10
checker	all words n=2	option.0(⟨⟩)	30
checker	all words n=2	truth.1(⟨⟩)	2
checker	mutation	option.0(⟨⟩)	38
checker	mutation	truth.0(⟨⟩)	82
checker	n>=15 reversed word	truth.0(⟨⟩)	3
checker	right	truth.1(⟨⟩)	29
checker	right n>=15	truth.1(⟨⟩)	3
checker	right, parts shuffled	truth.1(⟨⟩)	15
checker	shape	option.0(⟨⟩)	38
checker	shape	truth.0(⟨⟩)	19
constructor	partition n<=7	expected word	72
constructor	partition n>=15	expected word	3
runs 477 bad 0

## the same with plant.py's faulty programs
runs 477 bad 93
     46 checker
     47 constructor

## table.py
partitions 507 orderings n<=7 127 table equal True events [1742852, 1452864]

## price.py
hand formula, constructor on ones: n=1 (403, 39)  n=14 (5782, 535)  n=18159 (9999683, 1042228)  n=18160 work 10000286  differences 0
program	input	W	C	exact grant	W-1	C-1
constructor	⟨1⟩	403	39	⟨1,⟨⟩⟩	stop work	stop construction	ok
constructor	⟨2⟩	684	67	⟨2,⟨1,⟨⟩⟩⟩	stop work	stop construction	ok
constructor	⟨1,2,3⟩	7210	583	⟨4,⟨3,⟨2,⟨5,⟨1,⟨6,⟨⟩⟩⟩⟩⟩⟩⟩	stop work	stop construction	ok
constructor	⟨3,5⟩	19503	1751	⟨4,⟨3,⟨5,⟨6,⟨2,⟨7,⟨8,⟨1,⟨⟩⟩⟩⟩⟩⟩⟩⟩⟩	stop work	stop construction	ok
constructor	⟨7⟩	4765	440	⟨2,⟨3,⟨4,⟨5,⟨6,⟨7,⟨1,⟨⟩⟩⟩⟩⟩⟩⟩⟩	stop work	stop construction	ok
constructor	⟨2,2,1⟩	3627	303	⟨4,⟨3,⟨2,⟨1,⟨5,⟨⟩⟩⟩⟩⟩⟩	stop work	stop construction	ok
checker	⟨⟨1⟩,⟨1⟩⟩	1051	77	truth.1(⟨⟩)	stop work	stop construction	ok
checker	⟨⟨1,2,3⟩,⟨4,3,2,5,1,6⟩⟩	6973	472	truth.1(⟨⟩)	stop work	stop construction	ok
checker	⟨⟨3,5⟩,⟨4,3,5,6,2,7,8,1⟩⟩	11016	745	truth.1(⟨⟩)	stop work	stop construction	ok
checker	⟨⟨7⟩,⟨2,3,4,5,6,7,1⟩⟩	10383	681	truth.1(⟨⟩)	stop work	stop construction	ok
checker	⟨⟨2,2,1⟩,⟨4,3,2,1,5⟩⟩	5664	403	truth.1(⟨⟩)	stop work	stop construction	ok
checker	⟨⟨1,2⟩,⟨1,3,2⟩⟩	1550	104	truth.0(⟨⟩)	stop work	stop construction	ok
checker	⟨⟨3⟩,⟨1,2,3⟩⟩	2526	177	option.0(⟨⟩)	stop work	stop construction	ok
checker	5	11	0	option.0(⟨⟩)	stop work	no C no C	ok
bad 0
(first run of price.py differed by 1 at every n: my slip, 7 for 6 in the entry's fixed part; corrected against the sites, then 0 differences)

## frontier.py (own interpreter, W=C=10,000,000; arm, family, n, end, W, C, events)
checker	single	213	result	9988567	717170	922197
checker	single	214	stop	9999965	718342	923061
checker	single	window to	252
checker	staircase	304	result	9994154	831403	861739
checker	staircase	305	stop	9999999	833833	858054
checker	staircase	window to	343
checker	ones	328	result	9984759	684386	958646
checker	ones	329	stop	9999978	684164	956886
checker	ones	window to	367
checker	twos	275	result	9981942	1003925	750147
checker	twos	276	stop	9999999	1009323	745308
checker	twos	window to	314
constructor	staircase	202	result	9966613	871526	1266472
constructor	staircase	203	stop	9999993	872161	1272231
constructor	staircase	window to	241
constructor	single	775	result	9994504	1254000	96075
constructor	single	776	stop	9999969	1253738	93898
constructor	single	window to	814
constructor	ones	18159	result	9999683	1042228	1616154
constructor	ones	18160	stop	9999993	1042184	1616208
constructor	ones	window to	18170
constructor	twos	21102	result	9999418	1147893	1624857
constructor	twos	21103	stop	9999992	1147916	1624978
constructor	twos	window to	21113

## frontier_native.py (real evaluator; last number: bytes of records)
constructor	single	775	result	right answer	9994504	1254000	96075	4103365807	same as model
constructor	single	776	stop	work refused	9999969	1253738	93898	3378803871	same as model
checker	single	213	result	right answer	9988567	717170	922197	2715237520	same as model
checker	single	214	stop	work refused	9999965	718342	923061	2717520204	same as model
checker	twos	275	result	right answer	9981942	1003925	750147	2288401911	same as model
