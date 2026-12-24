# 0. What is already there, and what it does not show

SOURCE: read at 4f07c55f and on the branches named.

| What | It shows | It does not show |
|---|---|---|
| **The emitter's own checks** (`verify_order`, `form`, `print_check` in `calls.py`, `arms.py`) | its plan has the order that it wants; the printed text is that plan | that the plan is right. They share the emitter's idea of the program (`resolve`, `tail_calls`) |
| **`check_image.py`** | the machine code of the pinned build has the calls, tables and frames of the plan | anything about the program: a wrong plan compiled faithfully passes |
| **The comparison with the evaluator** (`a1_compare.py`, the set of E3) | these programs, on these starts, byte for byte | the next start. A call in last place that takes a frame is right for 63 turns |
| **The last-place branch** (`plans.py`) | walks the printed plan without C: 400 programs, "the values in every frame agree at each of 121,051 payments" | it reads the plan, not the C text, and only for runs that it makes |
| **`certify.py`** (`claude/cloud-2026-12-23-compiled-certificate`; Dot's seven patches in `dot/0481-…`) | the nearest to this task. Reads program and C text, imports nothing of the emitter, takes calls, analyses, shared operands **and rules**. 1,173 of 1,173 texts accepted, 30 planted faults refused | see below |
| **Lean, edition 3** (`reference/lean/E3`) | what the evaluator does: one end for each run, prices, totals | nothing about compiled programs |

**What `certify.py` leaves open**, and what is done about it here:

1. The digest of the subject comes from outside. In Dot's version there is no verdict without it. *Here the checker computes it from the program.*
2. A value may be let go later than its last use, or in another order. *Here the page's order is asked for (E3-b: "drop operands in reverse"; E3-d for a jump), so "too late" is refused.*
3. Its relation is a list of demands on the text (R1 to R6), not a relation between two states, and there is no theorem. *Here: [RELATION.md](RELATION.md), [THEOREM.md](THEOREM.md), and the core in Lean.*
4. Its facts about the runtime have no state before and after. *Here: [RUNTIME.md](RUNTIME.md).*

It stays ahead in one thing: it takes definitions by rules. `textcheck.py` was written after reading it. The two agree on every text of the repository that both take (REPORT.md). That is weaker evidence than two checkers written blind.
