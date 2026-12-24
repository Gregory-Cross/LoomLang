# Proposed install, not accepted

Install pinned siblings first according to their existing reviews. In particular, two-last-readings INSTALL replaces three-installs old09–12; use its intended 07/08 then new09–14 proof sequence, not both. Edition4 final series uses eight patches, with 7-lean providing its Lean source. This packet only adds a new reference/lean/E4-shelf directory. It does not change E3, E3-shelf, E4, examples, the compiler or main.

There is one cohesive independent new-folder patch. The five plaintext parts are transport shards, **not five separately applicable changes**. Verify each part's SHA-256 and length in patch/REASSEMBLE.json, concatenate in listed order to 01-new-E4-shelf.patch and verify full content SHA/length. Apply in a fresh scratch checkout of the named staged siblings (patch -p1 --dry-run first, then patch -p1). The source-ready folder/ in this delivery contains exactly the same files. Review before applying or integrating.

From reference/lean/E4-shelf, use official Lean4.34.0:
    python -B checks/check.py --lean /full/path/to/lean --faults
This uses a fresh system temporary object directory and does not write compiled output to E3/E3-shelf/E4. Optional --lock PATH shares a one-process build lock; --keep retains its own scratch if desired. Each Lean process bounded to 8GiB address space and120s, and shared lock wait180s. Linux tool invocation only verified; Windows NOT RUN. SHA mismatches are hard refusals; do not regenerate pins without reviewing the correct source and re-running proof checks. A failed checker, warning, cap or timeout is not a proof pass.

The package's check verifies exact source pins, explicit main statements, all imported project declarations' axioms, actual theorem-program dump vs independent JSON reader and kernel re-read, then optional isolated faults. The native shelf runner selection proposal is in RUNNER.md; not installed. No changes to granted permission or shared live workspace.
