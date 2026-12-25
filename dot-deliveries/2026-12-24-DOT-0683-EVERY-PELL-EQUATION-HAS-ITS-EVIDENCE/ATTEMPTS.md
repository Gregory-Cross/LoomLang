**SOURCE (actual attempts)**:
- Reduced683 R0: unsupported by_contra in core and several omega
  goals treated definitionally equal local aliases as different
  terms. R1 uses by_cases and explicit change, then PASS. The
  failed R0 declaration audits containing sorryAx are compile-error
  diagnostics, never accepted proofs or imported object modules.
- PeriodExists683 R1: PASS first actual build, after author source
  syntax adjustment prior to launching.
- Evidence683 R0: PASS.
- AcceptedE3683 R0: namespace start resolved to unrelated LoomE3
  value start. Qualified Pell.start in R1; PASS complete theorem.
- Size683 R0: two omega local alias goals, both corrected by
  explicitly changing the target to the local state's projections.
  Size R1 PASS.
- Initial E3 graph decoder check missed an explicit Lean.Elab.Command
  import; R1 adds it only. See actual graph outputs.
- Independent enumeration R0: assertion failure in the author's
  second coefficient reconstruction. R1 places the terminal
  period coefficient correctly before a repeated period.
  The theorem, exact recurrence, data and frozen expectations are
  unchanged. All 969 pass in R1.
The originally frozen inputs and final hashes are retained; initial
freeze files may accordingly differ from final post-correction files.
No failure is silently counted as a successful theorem.

Supplemental E4: the complete named draft acceptance dependency closure
passed within the stated caps, then the new universal E4 join R1
passed. Both graph identity checks passed (9 E3 / 8 E4 definitions).
No E4 theorem or object was inferred from the E3 run.
