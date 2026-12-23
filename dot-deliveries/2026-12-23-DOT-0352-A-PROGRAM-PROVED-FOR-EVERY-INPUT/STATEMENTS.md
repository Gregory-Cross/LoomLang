# Frozen theorem statements — Parity by repeated subtraction
PROPOSED program:
parity(n) = case compare(n,1) of order { 0 => 0; 1 => 1; else => parity(sub(n,2)) }
Natural result n mod 2. Entry is unary and self-call is in whole-result position. This is different from the supplied sum, gcd and list search. Choose it because it exercises both numbered branches, structural else, and recursive tail call while reducing the induction by exactly two; no multiplication or tuple input.
SOURCE E3 L19,27–51,53,73,77. For natural h define B(h)=bits(h); Qcmp(h,1) and Qsub(h,2) are the exact Price.lean quotes. Local, literal, call and entry cost (1,0), analysis free. Define T(h)=(2,0)+Qcmp(h,1), R(h)=(2,0)+Qsub(h,2)+(1,0). Body price P(0)=T(0)+(1,0); P(1)=T(1)+(1,0); P(n+2)=T(n+2)+R(n+2)+P(n). Total F(n)=(1,0)+P(n).
Freeze the following theorem signatures before writing proofs (all in LoomE3's actual model, no external axioms):
1. admitted : program.admitted = true.
2. computes (n : Nat) : Computes program [.nat n] body (.nat (n % 2)) (price n).
3. correct (n : Nat) : Price program none (.nat n) (fullPrice n) ∧ ∀ k o, Runs program none (.nat n) k o → fullPrice n ≤ k → o.result = .returned (.nat (n % 2)) ∧ total o.trace = fullPrice n.
4. workShort (n : Nat) (o : Outcome) : Runs program none (.nat n) ⟨(fullPrice n).W - 1,(fullPrice n).C⟩ o → o.result.isCut = true.
5. constructionShort (n : Nat) (o : Outcome) : Runs program none (.nat n) ⟨(fullPrice n).W,(fullPrice n).C - 1⟩ o → o.result.isCut = true.
No schedule interruption. "one unit less": subtract exactly one from either positive component of F, keep other unchanged. Prove positivity first. These statements quantify over all natural inputs and all applicable model runs. A witness run exists by peer theorem run_exactly_one (not assumed as an axiom). A cut does not promise the exact refused record, merely no completion and an actual model cut.
Native panel frozen: n=0..199 plus 255,256,257,511,512,513 (206 distinct); exact grant for each plus one work-short and one construction-short for each. Predict correct parity and exact full paid pair for exact grants; the shortages cut, compare full paid prefix from independent Python event sequence. The three wrong variants: base 1 returns 0 (fails arithmetic answer at n=1), step subtract 1 (fails preservation modulo 2 at n=2), step returns local n instead of recursion (fails n=2 and recursive-price obligation). No retuning based on results.
Resource: one native/check at a time, shared slot for actual evaluator, child 1GiB address space, 12s/start, stream 8,000,001 cap. Lean pinned 4.34.0 and fallback 4.19.0 compatibility separately if pinned fails; no modification to peer text, no sorry, axiom or native_decide.
2026-12-23T08:58:32Z

Supplementary freeze after pinned/compatibility toolchain blockers, prior to supplementary proof: on unchanged compiled Run/Price, independently construct the identical Program AST, define the same pair recurrence using componentwise addition (Allowance unavailable), prove recurrence answer function equals n%2, prove F.W>0 and F.C>0, and check concrete F(0),F(1),F(2). This is arithmetic-only, not a replacement for Computes/Price/cut theorems. Preserve original semantic theorem statements.
2026-12-23T08:59:30Z
Supplementary Run import itself exceeded 1GiB at elaboration startup. Prior to lower-import attempt freeze same arithmetic-only statements with an explicit standalone component pair (Budget), not the peer Run.Pair, while importing unchanged Price. This is only a checked calculation using actual Price quotes/Program AST if it compiles.
2026-12-23T08:59:42Z
Price import supplementary proof also exceeded 1GiB. Last fallback before checking: pure-lean mathematical recurrence answer(n)=n mod 2, width function and exact formula expansion F(0)=(28,2), F(1)=(28,2), F(2)=(84,5), F.W>0 and F.C>0. Re-express only numerical E3 rows from the bound page. No assertion of equivalence to peer AST, model Runs, Price or cut; keep both unsuccessful peer-import drafts.
2026-12-23T09:00:01Z
Native paper model and all 621 starts (618 panel cases + three intentionally wrong programs) frozen by exact forecast stream hash 97e6e4d78bc5dd770dea867508421ef75776e5c3ab0eff65a2db38235b018a09 before execution. Batch partition changes scheduling only, not inputs or predictions.
2026-12-23T09:01:42Z
