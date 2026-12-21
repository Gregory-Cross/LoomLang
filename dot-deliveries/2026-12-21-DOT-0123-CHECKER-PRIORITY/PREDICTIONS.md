# Sealed pre-check predictions

**INFERENCE.** For admissible direct carrier records, the five potential refusal classes in this cube are ordered D, C, B, H, E, where D = duplicate global name, C = zero parameters in the second declaration, B = reserved first binder, H = unknown first-body head, E = missing entry. The actual first cause is the first present member of that list. The empty set admits with entry index 0. Thus the 32 rows split 16/8/4/2/1/1.

The numeric mask uses D=1, C=2, B=4, H=8, E=16. The second name has byte offset `24 + 4B + 2H`, line 2, column 5. For every duplicate, the indices are 0 and 1. The name's location is not the parameter list, the first occurrence, or a body path. Mask 31 gives byte 30, line 2, column 5. Changing the second parameter list does not rewrite the second body's `y`; no body of that count-refused program is reached. Changing the first binder does not rewrite an `x` independently introduced by H.

In masks 6 and 22 the count error at the later name `spare` (byte 28, line 2, column 5; no expression path) wins against the first binder `tuple` (byte 9, line 1, column 10; no expression path), regardless of whether entry `main` or `missing` was supplied. Mask 24 in contrast locates the unknown head at body-root path `[]`, byte 12, line 1, column 13. Mask 16 has only the entry-argument location.

Moving the binder check into each declaration's count check should flip exactly 6, 14, 22 and 30 to a reserved-binder refusal. Moving the entry check to just before bodies should flip only 24 in the cube; moving it instead to just after globals should flip 18, 20, 22, 24, 26, 28 and 30. Both entry moves should additionally flip C15/C16; neither should change C14 because its bodies already pass.

The contrasting predictions are in `PRIORITY.json`: C02/C03 admit fixed targets 1/0 without executing bodies. C09/C10 put opposite bad siblings first, so the cause flips but the path stays `[1,0]` and the byte stays 26. C11 repairs only the left inner child; the bad head on the right now wins at `[1,1]`, byte 28. C12 predicts original index 1, later index 2 and byte 33 on line 3. C13 predicts the earlier duplicate over the later reserved global. No program invokes an evaluator.

Under the runbook, `predict.py` writes these hand expectations and direct records before the first model check. It renders source from records, rather than parsing source into records or asking either model for an expectation.
