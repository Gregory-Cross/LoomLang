# What the compiled runtime would need

PROPOSED. No code; nothing here was run. This page is about following the count of the edition, and then about real memory.

**Following the count.** Two numbers, V and R, and the limit. All three are naturals of the size of C + ρ·W and need the same care for overflow as the balances.

1. *Formation.* The size c is known at the point where C is checked. There: compare V + R + c with L, after the check of C and before storage is asked for. At Commit add c to V. If the storage can't be got, the run ends as an incomplete one, as today, and never as a refusal by L.
2. *Death.* When the last owner of a formed value goes, subtract its cost. The cost can be read off the header: width, number of fields, or 2. So no value needs a new field. A value of the document must be told from a formed one, by one bit or by its address. The releases must all be done before the next check. If a build puts off a release, to keep pauses short, it must subtract at the moment the release is due, not when the storage is really given back.
3. *Sharing.* The count of owners decides when a value dies. If a build shares equal contents, two formed values may have one storage: then it needs a count of costs for each formation, or it doesn't share. Under the new rule for names the simplest build doesn't share.
4. *Calls.* The room of each definition is a constant of the compiled program. An ordinary call adds it at its Commit, a return subtracts it, a jump does neither. The compiler computes it from the source by the table of L-c, not from its own frame: optimizing must not change it.
5. *Scopes.* A binding must be released where the edition says so. An optimizer may release earlier or keep a value in a register. But the subtraction from V has to happen as if it hadn't: at each check V must be that of the edition. If owners are counted only in part, the compiler has to show that the rest makes no difference at any check.
6. *Record.* One fragment at each check, one more way for a refusal to end, one number in the last line. The stop needs its storage prepared before the check, as the other stops do.

**Cost.** One addition and one comparison for each formation and call, one subtraction for each death and return. The number of releases doesn't grow, since E3 asks for them already. Letting go of a large value takes as many steps as it has parts, and this work isn't priced, as today.

**A program that is inlined or cut into tasks.** Inlining keeps the additions and subtractions of the calls it removes. Parallel evaluation would make V depend on the schedule. Then the count must be that of the serial order, or a new text is needed.

**Real memory.** The count is a statement about digits, slots and frames, not about bytes. For a claim "this run needs at most B bytes" one needs besides:

- for each kind of value a bound on its bytes: header, count of owners, rounding of digits to words, spare capacity. So bytes ≤ α·V + β·(number of values), and each value costs at least 1, which gives bytes ≤ (α+β)·V;
- for each definition a bound of its machine frame by its room, including saved registers and call overhead, and then bytes of the stack ≤ γ·R plus the stack below the entry;
- the constant part: document, text, tables, the buffer for one line of the record. Lines hold what waits, so a line can itself be as long as R times a constant;
- what the allocator loses to gaps. That needs a measurement or an allocator with a proved bound;
- the storage of an event in flight: digits of a result before Commit are covered by g, the workspace of an operation isn't. Its price in W bounds it.

With α, β, γ proved for a build, a limit L would for the first time give a bound on memory that doesn't grow with W. The frame limit of a compiled program (contract 114) could then be derived from L instead of being a number of its own. That is a reason to count rooms.
