# Output of check_hand_examples.py: no fault, then three planted faults

```
## 
ok  A funded: debit of the event [29, 3]
ok  A funded: result, balance left (5, [0, 0])
ok  A one less on each axis: requested, deficits ([29, 3], [1, 1])
ok  A one less: nothing paid, stop on work ([0, 0], {'axis': 'work'})
ok  A one less: no hold, no sizing []
ok  B first formation: interned, name formed 1 (False, True)
ok  B second formation: interned, name formed 1 (True, True)
ok  B both pay the full price ([29, 3], [29, 3])
ok  C the two orders differ False
ok  C record keeps UTF-8 order True
ok  C binary64 would lose the natural (9007199254740993, False)
11 checks, all hold
exit 0
## --fault price
BAD A funded: debit of the event got [0, 0] expected [25, 3]
exit 1
## --fault name
ok  A funded: debit of the event [29, 3]
ok  A funded: result, balance left (5, [0, 0])
ok  A one less on each axis: requested, deficits ([29, 3], [1, 1])
ok  A one less: nothing paid, stop on work ([0, 0], {'axis': 'work'})
ok  A one less: no hold, no sizing []
ok  B first formation: interned, name formed 1 (False, True)
BAD B second formation: interned, name formed 1 got (True, True) expected (False, True)
exit 1
## --fault order
ok  A funded: debit of the event [29, 3]
ok  A funded: result, balance left (5, [0, 0])
ok  A one less on each axis: requested, deficits ([29, 3], [1, 1])
ok  A one less: nothing paid, stop on work ([0, 0], {'axis': 'work'})
ok  A one less: no hold, no sizing []
ok  B first formation: interned, name formed 1 (False, True)
ok  B second formation: interned, name formed 1 (True, True)
ok  B both pay the full price ([29, 3], [29, 3])
ok  C the two orders differ False
BAD C record keeps UTF-8 order got False expected True
exit 1
```

Bindings of the delivery, recomputed: 13 of 13 outputs and 2 of 2 inputs match.
Patch: git apply --check and git apply on a copy of the delivery, result identical to the edited copy.
