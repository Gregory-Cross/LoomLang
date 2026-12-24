# Frozen 40 changes
Synthetic independent theorem family, four dependency shapes per five
parameters n=1..5. Baseline theorem uses an opaque/def/inductive wrapper/instance
under the theorem's unchanged statement, whose predicate says x=n. Weak versions
replace the corresponding lower predicate with True (or x=x, in alternating
controls); the proof is adjusted legally. Expect all 20 move. Benign variants,
one per corresponding baseline: rename declaration-local binder; reformat and
comment; replace theorem proof by another valid proof; split and import same
public declarations in reversed module order. Expect no move for the first
three unless elaboration inserts different dependency statements/terms; expect
no move for the last if public names remain and imports do not change selected
instances. Report separately from actual shelf theorem pins.

Concrete fixture code frozen in fixtures.py: F10 through F53. For each n,
0 changes good x := x=n to True; benign renames x in the def.
1 changes opaque selected := n to 0 under good x := x=n ∨ selected=0;
benign replaces theorem proof syntax with by exact.
2 adds an arbitrary-index constructor to indexed inductive Good, benign
only adds comment. 3 replaces chosen instance predicate x=n+commonA-commonB
with True, benign reorders imports CommonA/CommonB. Same theorem names and
statement text, each existential proof still valid. All 20 weak expected MOVE;
all 20 benign expected STABLE. The reviewer gets F10,F11,F12,F13,F20 weak
and those five benign, before execution. These are synthetic weak-under-type
controls, not mutations of actual shelf proofs. 
