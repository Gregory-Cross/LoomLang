# Card 0681 coauthor: kernel-checked typed Pell widths and totality

**PASS, scoped.** The numeric invariant, per-row numerical intermediates, and existence of actual E4 source Returns for every typed natural input are kernel checked. This packet does not itself bound the actual Returns price. The separate source-price route proof must establish that bound; the existence result supplies its termination premise.

SOURCE: all 816 staged input rows independently matched the named manifest (base and digest in INPUT-CHECK.json). Actual E4 source was read from the exact named prior joined program-10 patch; rebuilt Loop and Main and their declared dependencies, with matching verified cache objects where applicable. See SOURCE-LOOP.log and TOTAL-R1.log for source/object identities. No native test or runtime/limit probe was undertaken by this coauthor.

### Width lemmas

- BoundLoop681.lean: `convWidth B i = 1+i*(B+1)`, `wideH B L = 2*(L+1)*(B+1)+4`. B covers all raw natural fields including mode, period length and row fields. With B≥3, i≤L, prior raw fields within B, odd≤1, and four convergents within convWidth B i, seed and every typed row step preserve the invariant. The multiplier is previous ap, not the new row coefficient. No row correctness assumption is used. No assumption that the supplied witness proves Pell minimality. Main squares, finish products and the typed getter are separately proved.
- LoopTemps681.lean: BoundLoop.temps bounds all members of the listed 38 numerical row temporaries by H, with the same raw shape and invariant, including products/sums before a mathematical refusal.

### Actual source typed totality

- PellTotal681.lean: finish_total681 establishes existence of an actual source value on every natural finish argument, including all modes.
- loop_value_total681 establishes existence on any entered typed list of natural triples (i<length), without assuming rowCheck. Recursion decreases L−i; early no and final-period failure are included.
- main_value_total681 and main_returns_exists681 establish existence of an actual source value and Returns for all d,x,y,mode,a0 and typed lists of natural triples, including empty and mathematically false evidence. No width restriction, correctness witness premise, or grant condition in the existence theorem.
- Exact theorem: LoomE4.ShelfPell.main_returns_exists681 (d x y mode a0:Nat)(rows:List PellBound681.Row): ∃ v p, Returns program (typedPellInput681 d x y mode a0 rows) v p. This is not a claim that a specific finite purchased allowance suffices, nor a theorem covering arbitrary untyped Value shapes.

Linux Lean4.34 core, one thread, 8GiB VAS, 150s per proof after shared-lock acquisition (wait180s). Final successful theorem audits show only propext, choice, Quot.sound (or subset). Initial drafts and failures are retained separately: BoundLoop R0 association/lookup normalization; LoopTemps R0 projection/equality normalization; PellTotal R0 period substitution did not rewrite rowCheck, R1 explicit substitution fixes it without changing theorem. Freeze files identify the original named source at each phase; the R0 drafts carry a .lean.txt suffix after revision. Logs have only scratch path spelling redacted; LOG-PROVENANCE binds original bytes. No failed/partial module is counted as established.
