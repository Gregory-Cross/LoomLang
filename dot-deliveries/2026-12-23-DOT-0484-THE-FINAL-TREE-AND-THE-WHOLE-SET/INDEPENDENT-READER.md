# 0484 independent table-only reader

I read only the supplied four result tables: PATCH-RESULTS.json, TREE-SHA256.tsv, EXPECTED-INVENTORY.tsv and INVENTORY.json. Recounted rows and checked keys, paired observations and consistency with summaries using an independent Python csv/JSON parser. No source, archive member, patch bytes, author report or executable was inspected. This is a table-consistency check, not independent execution or hash verification against underlying files.

## Patches
- 11 distinct listed patch paths: 6 applied, 1 STOPPED, 4 NOT RUN.
- Each of the first seven rows has check_exit 0. Row 7 nonetheless records STOPPED and contains the explicit diagnostic "Hunk #1 succeeded at 399 (offset -1 lines)." Its successful check exit is not evidence of application. The four subsequent rows contain no check exit or diagnostic.
- The two NOT RUN patches `repair-a.patch` and `reports-of-a4.patch` list the same digest. No claim about their contents beyond the table.
- The union of paths in the six applied rows' "Checking patch" diagnostics is 23 distinct paths. It equals the set of changed paths in the tree table exactly (symmetric difference empty).

## Tree
487 distinct paths, 464 unchanged, 17 modified existing files, 6 additions (before "-"), no deletions. Thus 481 preexisting paths and 487 after. All populated digest fields are lowercase 64-hex. The six additions are E4/EDITION.md, E4/checks.json, E4/descriptor.json under compiler/m2/editions; a4_event.h, a4_nat.c, a4_nat.h under compiler/m2/runtime. The changed-path count 23 includes all six additions, not just changes to existing base files.

## Stored expectations and actual observations
- 508 distinct document names and 508 distinct document SHA-256 strings; 1,016 rows.
- Every name occurs exactly twice, once ordinary and once linked-exact; the paired rows have identical document digest and stored exit class. No pair anomaly.
- Ordinary: 454 rows exit 0, 54 exit 2. Linked-exact: 454 rows exit 0, 54 exit 2. Totals 908 exit 0, 108 exit 2 (454 and 54 documents respectively).
- All 908 stored exit-0 records have positive byte lengths; all 108 stored exit-2 records have zero length and the empty-string SHA-256. Total stored byte count 16,525,235. All tabulated document and stored-result hashes have valid lowercase 64-hex form.
- All 1,016 reference statuses and all 1,016 compiled statuses are NOT RUN; every corresponding exit, byte count, digest and elapsed-time field is empty. Thus actual reference and compiled rows are both zero.
- INVENTORY.json agrees with each independently countable summary: documents 508, rows 1,016, exits 908/108, actual 0/0. Its archive_digest_matches 1,016 assertion cannot be reverified from these four tables alone (the underlying archive is outside my assigned read scope).

**Disposition: internally consistent supplied tables.** No claim of execution, compiled/reference agreement, source correctness, patch application independently replayed, or archive hash validation.
