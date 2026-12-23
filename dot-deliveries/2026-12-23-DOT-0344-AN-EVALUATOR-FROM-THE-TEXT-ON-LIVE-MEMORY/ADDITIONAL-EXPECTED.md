# Supplemental predictions (before supplemental implementation/run)

For N=40 and pool 0,1 document values, one unary entry and no interruption:
A repeated sub(current,0), current initially doc 1: each returns formed 1 of width 1, room4, peak6 (two successive formed numbers), C40.
B repeated one-field tuple then get index 0, starting doc 1: tuple forms cost2; get returns original document 1; room4, V peak2, peak6, C80.
C repeated one-field tuple then length, starting doc 1: tuple cost2, length forms 1 width1; room3, at length commit the previous result held as tuple field (except first), V up to 4; peak7, C120.
D repeated one-field nesting of tuple, starting doc 1: all forty tuples stay reachable in final; room3 and peak83, C80.
E arithmetic L refusal after W and C sufficient: add 2+2 with L=6 gives peak4, spent [3,0], refusal LiveCheck deficit1, Release work hold.
F same start W=31 and L=6: work refusal, peak4, spent[3,0], no LiveCheck at add.
G same start C=2 and L=6: construction refusal, same committed prefix, no LiveCheck at add.
H rule-defined identity var x on single document argument: caller room3, rules callee room4; peak7, paid[4,0].
I rule-defined function with only option.1(empty) pattern on input doc 2: call paid, failure no-rule; callee room3, peak6, paid[3,0].
J duplicate occurrence in a two-field tuple (both children evaluate same written empty tuple): room4, visits 1 and 2, distinct formed identities, peak9, paid[8,5].
K document natural 2^4096 supplied input, returning it with C=0,L=3: peak3, paid[2,0], huge bit width not accounted by L, by design.
