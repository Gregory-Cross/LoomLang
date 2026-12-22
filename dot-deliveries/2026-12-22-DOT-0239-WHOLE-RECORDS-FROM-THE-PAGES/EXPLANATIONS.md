# Twelve selected hand cases: semantic accounting before wire claims
SOURCE E3-b 19–55 and E3-c 59–71 govern these cases. Every case starts with a paid entry and an explicit, paid literal initializer under a structural let, which contributes no debit. The initializer also differentiates the 16 written variants. All numeric predictions are INFERENCE, not actual capture.

1. **S00-01, literal (3,0).** Entry pays 1, initializer reads 1, let extends, final literal reads 1. Same natural reference v1, no formation. A short at the last read preserves earlier 2 but no final result. Linked sample = final read's (1,0), (0,0).
2. **S02-02, repeated field and let (12,3).** After two initial work events, two local reads pay separately (1,0). Width h=2 twice, j=2, invoice (4+2+1,3)=(7,3). Fresh tuple then returned by a paid read of the new let binder. Pending frames need ordered references and earlier contributions; exact REF frame names missing.
3. **S03-01, direct repeated fields (9,3).** Two aliases of width one, read separately, give (5,3). The returned tuple is one object but two positions; projection visits both. Compound text spelling and physical access record shape remain gaps.
4. **S05-02, case form (7,2).** Two initial work events and payload read (1,0), then a.1 carrying width two: (2+2,2)=(4,2). One slot, one logical name, no second projection charge.
5. **S07-01, fresh zero subtraction (27,1).** Entry+initializer+two local reads = 4. Both operands width one, p=4, R=1, T=16, W=1+1+1+16+4=23. Zero of width one with no catalogue zero: [formed,1]. Work-short sees singleton width set {1}, not a measured digit result; construction-short after funded work releases the work reservation.
6. **S07-02, seeded zero subtraction (32,1).** Width-two inputs; p=4, R=2, W=2+2+2+16+6=28. Same value zero, seeded canonical-zero name, interning hit, still C=1. Contrasts logical identity, not a controlled single-variable comparison since operands and catalogue differ.
7. **S08-01, equal compare (28,2).** Equal width-one operands: (1+1+3+16+1+2,2)=(24,2). Bit zero inspected, equal yields order.1(empty). Reserve terms are work terms, not additional debits. No digits at work-short.
8. **S14-01, same-choice else (7,2).** Initial work+payload read=3, case form (3,2); else (ordinal 1, branch 0 written), header not slot read. Else literal pays 1. Enter/select paired by visit and activation.
9. **S16-01, bare structural none (9,3).** Analysis of natural yields admitted none; no else, no select price. Keep supplying local-read ordinal separate from structural origin. Other tuple field is a freshly paid local read, formation (5,3) from h=1+1.
10. **S17-01, bare none in call (15,5).** First actual a tuple of z: read then (3,2). Second actual from outside analysis is structural none witnessed by subject read. Distinct earlier supplier events assigned at quote; paid (1,0), no second callee entry. Two callee locals then tuple (5,3). Result supplier is the caller Commit, never body debit.
11. **S18-03, nearest unmatched failure (4,0).** Entry, initializer, local actual, paid call. Three heads rejected at kind test, ordered vector retained, empty held set. No extra charge. W-short call instead reaches unreached matcher, unchanged earlier prefix.
12. **S19-01, self-tail replacement (21,6).** Three nested cases cost (3,2) each after payload read. Original call pays 1 then two self calls through selected whole-result branches each preceded by paid binder read; final a.0 unwraps via paid local. New ordinary call depth, self transfer replaces activation at unchanged depth, creator preserved, incoming changes and visits advance. No physical holder claim.

The selected exact traces below use the frozen normalized model. Final work-short contrasts are indexed by REPLAY. This is a hand reading of decisive events with appended line summaries, not filled missing byte schema.

### S00-01

- 1. ['d', 'entry', 1, 1]: entry, pre [3, 0], request/debit [1, 0], Commit 1, post [2, 0]. Result name not per-event.
- 2. ['d', 'n1', 1, 1]: literal, pre [2, 0], request/debit [1, 0], Commit 2, post [1, 0]. Result name v1.
- 3. ['d', 'n0', None, 1]: let-extension, paid prefix 2, available [1, 0]; selection not selection. No debit.
- 4. ['d', 'n2', 1, 1]: literal, pre [1, 0], request/debit [1, 0], Commit 3, post [0, 0]. Result name v1.

Linked debit [1, 0]; sampled availability [0, 0].
Final work-short contrast: grant [2, 0], prior paid [2, 0], 2 commits, normalized record digest c3051ce254799530d511234fd43d7e5bd5138d1326681f3964d71083523abcc2.

### S02-02

- 1. ['d', 'entry', 1, 1]: entry, pre [12, 3], request/debit [1, 0], Commit 1, post [11, 3]. Result name not per-event.
- 2. ['d', 'n1', 1, 1]: literal, pre [11, 3], request/debit [1, 0], Commit 2, post [10, 3]. Result name v2.
- 3. ['d', 'n0', None, 1]: let-extension, paid prefix 2, available [10, 3]; selection not selection. No debit.
- 4. ['d', 'n4', 1, 1]: local, pre [10, 3], request/debit [1, 0], Commit 3, post [9, 3]. Result name v2.
- 5. ['d', 'n5', 1, 1]: local, pre [9, 3], request/debit [1, 0], Commit 4, post [8, 3]. Result name v2.
- 6. ['d', 'n3', 1, 1]: tuple, pre [8, 3], request/debit [7, 3], Commit 5, post [1, 0]. Result name ['formed', 1].
- 7. ['d', 'n2', None, 1]: let-extension, paid prefix 5, available [1, 0]; selection not selection. No debit.
- 8. ['d', 'n6', 1, 1]: local, pre [1, 0], request/debit [1, 0], Commit 6, post [0, 0]. Result name ['formed', 1].

Linked debit [7, 3]; sampled availability [1, 0].
Final work-short contrast: grant [11, 3], prior paid [11, 3], 5 commits, normalized record digest a2ba2b782c63b2a025a424f92c4b97b50bc632b75a1540afc661314d20422d60.

### S03-01

- 1. ['d', 'entry', 1, 1]: entry, pre [9, 3], request/debit [1, 0], Commit 1, post [8, 3]. Result name not per-event.
- 2. ['d', 'n1', 1, 1]: literal, pre [8, 3], request/debit [1, 0], Commit 2, post [7, 3]. Result name v1.
- 3. ['d', 'n0', None, 1]: let-extension, paid prefix 2, available [7, 3]; selection not selection. No debit.
- 4. ['d', 'n3', 1, 1]: local, pre [7, 3], request/debit [1, 0], Commit 3, post [6, 3]. Result name v1.
- 5. ['d', 'n4', 1, 1]: local, pre [6, 3], request/debit [1, 0], Commit 4, post [5, 3]. Result name v1.
- 6. ['d', 'n2', 1, 1]: tuple, pre [5, 3], request/debit [5, 3], Commit 5, post [0, 0]. Result name ['formed', 1].

Linked debit [5, 3]; sampled availability [0, 0].
Final work-short contrast: grant [8, 3], prior paid [4, 0], 4 commits, normalized record digest 95995039a2697f09d06473873f26b9caab4a66366c7b33805930b227e2be34e0.

### S05-02

- 1. ['d', 'entry', 1, 1]: entry, pre [7, 2], request/debit [1, 0], Commit 1, post [6, 2]. Result name not per-event.
- 2. ['d', 'n1', 1, 1]: literal, pre [6, 2], request/debit [1, 0], Commit 2, post [5, 2]. Result name v2.
- 3. ['d', 'n0', None, 1]: let-extension, paid prefix 2, available [5, 2]; selection not selection. No debit.
- 4. ['d', 'n3', 1, 1]: local, pre [5, 2], request/debit [1, 0], Commit 3, post [4, 2]. Result name v2.
- 5. ['d', 'n2', 1, 1]: case, pre [4, 2], request/debit [4, 2], Commit 4, post [0, 0]. Result name ['formed', 1].

Linked debit [4, 2]; sampled availability [0, 0].
Final work-short contrast: grant [6, 2], prior paid [3, 0], 3 commits, normalized record digest d869fecda8a1f71071c46cb1d73f21abdb97948c644cc588ec54a8dc1291a721.

### S07-01

- 1. ['d', 'entry', 1, 1]: entry, pre [27, 1], request/debit [1, 0], Commit 1, post [26, 1]. Result name not per-event.
- 2. ['d', 'n1', 1, 1]: literal, pre [26, 1], request/debit [1, 0], Commit 2, post [25, 1]. Result name v1.
- 3. ['d', 'n0', None, 1]: let-extension, paid prefix 2, available [25, 1]; selection not selection. No debit.
- 4. ['d', 'n3', 1, 1]: local, pre [25, 1], request/debit [1, 0], Commit 3, post [24, 1]. Result name v1.
- 5. ['d', 'n4', 1, 1]: local, pre [24, 1], request/debit [1, 0], Commit 4, post [23, 1]. Result name v1.
- 6. ['d', 'n2', 1, 1]: sub, pre [23, 1], request/debit [23, 1], Commit 5, post [0, 0]. Result name ['formed', 1].

Linked debit [23, 1]; sampled availability [0, 0].
Final work-short contrast: grant [26, 1], prior paid [4, 0], 4 commits, normalized record digest a1a69f635ec56b90283900a9b0e234f8445cfaf08a584e7852ee784f19076bd7.

### S07-02

- 1. ['d', 'entry', 1, 1]: entry, pre [32, 1], request/debit [1, 0], Commit 1, post [31, 1]. Result name not per-event.
- 2. ['d', 'n1', 1, 1]: literal, pre [31, 1], request/debit [1, 0], Commit 2, post [30, 1]. Result name v2.
- 3. ['d', 'n0', None, 1]: let-extension, paid prefix 2, available [30, 1]; selection not selection. No debit.
- 4. ['d', 'n3', 1, 1]: local, pre [30, 1], request/debit [1, 0], Commit 3, post [29, 1]. Result name v2.
- 5. ['d', 'n4', 1, 1]: local, pre [29, 1], request/debit [1, 0], Commit 4, post [28, 1]. Result name v2.
- 6. ['d', 'n2', 1, 1]: sub, pre [28, 1], request/debit [28, 1], Commit 5, post [0, 0]. Result name ['canonical', 'natural-zero'].

Linked debit [28, 1]; sampled availability [0, 0].
Final work-short contrast: grant [31, 1], prior paid [4, 0], 4 commits, normalized record digest fbb2c1d5f83c193a655177e069d39c4f02a49f36a7e29f2660dc501f1d7584bc.

### S08-01

- 1. ['d', 'entry', 1, 1]: entry, pre [28, 2], request/debit [1, 0], Commit 1, post [27, 2]. Result name not per-event.
- 2. ['d', 'n1', 1, 1]: literal, pre [27, 2], request/debit [1, 0], Commit 2, post [26, 2]. Result name v1.
- 3. ['d', 'n0', None, 1]: let-extension, paid prefix 2, available [26, 2]; selection not selection. No debit.
- 4. ['d', 'n3', 1, 1]: local, pre [26, 2], request/debit [1, 0], Commit 3, post [25, 2]. Result name v1.
- 5. ['d', 'n4', 1, 1]: literal, pre [25, 2], request/debit [1, 0], Commit 4, post [24, 2]. Result name v1.
- 6. ['d', 'n2', 1, 1]: compare.same-width, pre [24, 2], request/debit [24, 2], Commit 5, post [0, 0]. Result name ['formed', 1].

Linked debit [24, 2]; sampled availability [0, 0].
Final work-short contrast: grant [27, 2], prior paid [4, 0], 4 commits, normalized record digest 7bdd56ea29c73037400f92b27c26bf85563f71b13135a949663fa2222706cf67.

### S14-01

- 1. ['d', 'entry', 1, 1]: entry, pre [7, 2], request/debit [1, 0], Commit 1, post [6, 2]. Result name not per-event.
- 2. ['d', 'n1', 1, 1]: literal, pre [6, 2], request/debit [1, 0], Commit 2, post [5, 2]. Result name v1.
- 3. ['d', 'n0', None, 1]: let-extension, paid prefix 2, available [5, 2]; selection not selection. No debit.
- 4. ['d', 'n2', 1, 1]: analysis-enter, paid prefix 2, available [5, 2]; selection not selection. No debit.
- 5. ['d', 'n4', 1, 1]: local, pre [5, 2], request/debit [1, 0], Commit 3, post [4, 2]. Result name v1.
- 6. ['d', 'n3', 1, 1]: case, pre [4, 2], request/debit [3, 2], Commit 4, post [1, 0]. Result name ['formed', 1].
- 7. ['d', 'n2', 1, 1]: analysis-select, paid prefix 4, available [1, 0]; selection else. No debit.
- 8. ['d', 'n6', 1, 1]: literal, pre [1, 0], request/debit [1, 0], Commit 5, post [0, 0]. Result name v1.

Linked debit [3, 2]; sampled availability [1, 0].
Final work-short contrast: grant [6, 2], prior paid [6, 2], 4 commits, normalized record digest 8932ea380dd5cfc021aeaa66b66fa59bafdca1e6a468725be4c9b7bbcaddaf13.

### S16-01

- 1. ['d', 'entry', 1, 1]: entry, pre [9, 3], request/debit [1, 0], Commit 1, post [8, 3]. Result name not per-event.
- 2. ['d', 'n1', 1, 1]: literal, pre [8, 3], request/debit [1, 0], Commit 2, post [7, 3]. Result name v1.
- 3. ['d', 'n0', None, 1]: let-extension, paid prefix 2, available [7, 3]; selection not selection. No debit.
- 4. ['d', 'n3', 1, 1]: analysis-enter, paid prefix 2, available [7, 3]; selection not selection. No debit.
- 5. ['d', 'n4', 1, 1]: local, pre [7, 3], request/debit [1, 0], Commit 3, post [6, 3]. Result name v1.
- 6. ['d', 'n3', 1, 1]: analysis-select, paid prefix 3, available [6, 3]; selection outside. No debit.
- 7. ['d', 'n7', 1, 1]: local, pre [6, 3], request/debit [1, 0], Commit 4, post [5, 3]. Result name v1.
- 8. ['d', 'n2', 1, 1]: tuple, pre [5, 3], request/debit [5, 3], Commit 5, post [0, 0]. Result name ['formed', 1].

Linked debit [5, 3]; sampled availability [0, 0].
Final work-short contrast: grant [8, 3], prior paid [4, 0], 4 commits, normalized record digest 6ca27771f811637ac44471d295b3e2a774fdecc5768e4b153db80986120d5b71.

### S17-01

- 1. ['d', 'entry', 1, 1]: entry, pre [15, 5], request/debit [1, 0], Commit 1, post [14, 5]. Result name not per-event.
- 2. ['d', 'n1', 1, 1]: literal, pre [14, 5], request/debit [1, 0], Commit 2, post [13, 5]. Result name v1.
- 3. ['d', 'n0', None, 1]: let-extension, paid prefix 2, available [13, 5]; selection not selection. No debit.
- 4. ['d', 'n4', 1, 1]: local, pre [13, 5], request/debit [1, 0], Commit 3, post [12, 5]. Result name v1.
- 5. ['d', 'n3', 1, 1]: tuple, pre [12, 5], request/debit [3, 2], Commit 4, post [9, 3]. Result name ['formed', 1].
- 6. ['d', 'n5', 1, 1]: analysis-enter, paid prefix 4, available [9, 3]; selection not selection. No debit.
- 7. ['d', 'n6', 1, 1]: local, pre [9, 3], request/debit [1, 0], Commit 5, post [8, 3]. Result name v1.
- 8. ['d', 'n5', 1, 1]: analysis-select, paid prefix 5, available [8, 3]; selection outside. No debit.
- 9. ['d', 'n2', 1, 1]: call, pre [8, 3], request/debit [1, 0], Commit 6, post [7, 3]. Result name not per-event.
- 10. ['f', 'n1', 1, 2]: local, pre [7, 3], request/debit [1, 0], Commit 7, post [6, 3]. Result name ['formed', 1].
- 11. ['f', 'n2', 1, 2]: local, pre [6, 3], request/debit [1, 0], Commit 8, post [5, 3]. Result name none.
- 12. ['f', 'n0', 1, 2]: tuple, pre [5, 3], request/debit [5, 3], Commit 9, post [0, 0]. Result name ['formed', 2].

Linked debit [1, 0]; sampled availability [7, 3].
Final work-short contrast: grant [14, 5], prior paid [10, 2], 8 commits, normalized record digest 05179c8c5c3eb6af9eb97e30727c340f76e35a612970c75425c6d22991d87c15.

### S18-03

- 1. ['d', 'entry', 1, 1]: entry, pre [4, 0], request/debit [1, 0], Commit 1, post [3, 0]. Result name not per-event.
- 2. ['d', 'n1', 1, 1]: literal, pre [3, 0], request/debit [1, 0], Commit 2, post [2, 0]. Result name v3.
- 3. ['d', 'n0', None, 1]: let-extension, paid prefix 2, available [2, 0]; selection not selection. No debit.
- 4. ['d', 'n3', 1, 1]: local, pre [2, 0], request/debit [1, 0], Commit 3, post [1, 0]. Result name v3.
- 5. ['d', 'n2', 1, 1]: call, pre [1, 0], request/debit [1, 0], Commit 4, post [0, 0]. Result name not per-event.
- 6. ['d', 'n2', 1, 1]: rule-selection, paid prefix 4, available [0, 0]; selection unmatched. No debit.

Linked debit [1, 0]; sampled availability [0, 0].
Final work-short contrast: grant [3, 0], prior paid [3, 0], 3 commits, normalized record digest a20b7035a069e4ec332050c00087c4aca811170581274e4bc938a86ff51302e1.

### S19-01

- 1. ['d', 'entry', 1, 1]: entry, pre [21, 6], request/debit [1, 0], Commit 1, post [20, 6]. Result name not per-event.
- 2. ['d', 'n1', 1, 1]: literal, pre [20, 6], request/debit [1, 0], Commit 2, post [19, 6]. Result name v1.
- 3. ['d', 'n0', None, 1]: let-extension, paid prefix 2, available [19, 6]; selection not selection. No debit.
- 4. ['d', 'n6', 1, 1]: local, pre [19, 6], request/debit [1, 0], Commit 3, post [18, 6]. Result name v1.
- 5. ['d', 'n5', 1, 1]: case, pre [18, 6], request/debit [3, 2], Commit 4, post [15, 4]. Result name ['formed', 1].
- 6. ['d', 'n4', 1, 1]: case, pre [15, 4], request/debit [3, 2], Commit 5, post [12, 2]. Result name ['formed', 2].
- 7. ['d', 'n3', 1, 1]: case, pre [12, 2], request/debit [3, 2], Commit 6, post [9, 0]. Result name ['formed', 3].
- 8. ['d', 'n2', 1, 1]: call, pre [9, 0], request/debit [1, 0], Commit 7, post [8, 0]. Result name not per-event.
- 9. ['f', 'n0', 1, 2]: analysis-enter, paid prefix 7, available [8, 0]; selection not selection. No debit.
- 10. ['f', 'n1', 1, 2]: local, pre [8, 0], request/debit [1, 0], Commit 8, post [7, 0]. Result name ['formed', 3].
- 11. ['f', 'n0', 1, 2]: analysis-select, paid prefix 8, available [7, 0]; selection branch. No debit.
- 12. ['f', 'n3', 1, 2]: local, pre [7, 0], request/debit [1, 0], Commit 9, post [6, 0]. Result name ['formed', 2].
- 13. ['f', 'n2', 1, 2]: call, pre [6, 0], request/debit [1, 0], Commit 10, post [5, 0]. Result name not per-event.
- 14. ['f', 'n0', 2, 3]: analysis-enter, paid prefix 10, available [5, 0]; selection not selection. No debit.
- 15. ['f', 'n1', 2, 3]: local, pre [5, 0], request/debit [1, 0], Commit 11, post [4, 0]. Result name ['formed', 2].
- 16. ['f', 'n0', 2, 3]: analysis-select, paid prefix 11, available [4, 0]; selection branch. No debit.
- 17. ['f', 'n3', 2, 3]: local, pre [4, 0], request/debit [1, 0], Commit 12, post [3, 0]. Result name ['formed', 1].
- 18. ['f', 'n2', 2, 3]: call, pre [3, 0], request/debit [1, 0], Commit 13, post [2, 0]. Result name not per-event.
- 19. ['f', 'n0', 3, 4]: analysis-enter, paid prefix 13, available [2, 0]; selection not selection. No debit.
- 20. ['f', 'n1', 3, 4]: local, pre [2, 0], request/debit [1, 0], Commit 14, post [1, 0]. Result name ['formed', 1].
- 21. ['f', 'n0', 3, 4]: analysis-select, paid prefix 14, available [1, 0]; selection branch. No debit.
- 22. ['f', 'n4', 1, 4]: local, pre [1, 0], request/debit [1, 0], Commit 15, post [0, 0]. Result name v1.

Linked debit [1, 0]; sampled availability [8, 0].
Final work-short contrast: grant [20, 6], prior paid [20, 6], 14 commits, normalized record digest b3e79b49744c6852262d799448ada0f5d28101e95b058c0e3d77b4c40d70466a.
