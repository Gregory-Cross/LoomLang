# Record words used as program names
This is a ready-to-run E3 ordinary/linked-exact adversarial-name packet.
1. Read REPORT.md and ROLE-MATRIX.tsv; each row gives actual result by legal name role. Dot's tests are Linux author evidence, not installed acceptance.
2. Verify exact archive (only read): python3 -B unpack.py name_records
3. To recover all 5,322 name inputs and actual expected stdout/stderr bytes into a new folder: python3 -B unpack.py name_records --out extracted
   To extract just one ID, add --id ID; list IDs by unpack.py plan --out PLAN.jsonl.
4. A comparer under test should use the matching actual input and golden stdout for the SAME named program, and the specified observer. Expected nonzero invalid-name diagnostics are in .stderr. Do not ask renamed and neutral programs to have byte-identical records: their data names intentionally differ.
5. To repeat the alpha test, recover plan and supp_plan JSONL separately, then use run_names.py PLAN.jsonl /path/to/verified/evaluator fresh.gz 0 2649. Repeat supplement 0 12. Hold native shared lock; exact regular Linux evaluator SHA in REPORT. It constructs the input and transforms neutral baseline at 61 checked identity paths only, comparing JSON object key sets, records and array order. No string search used for verdicts.
6. To isolate a text-search bug, unpack collision_records: choice-formed produces a document case named formed but no formed reference; definition-interned no interned member; choice-interned supplies a dynamic key "interned" but no structural member; definition-WorkHold has no WorkHold phase. All return normally. Binder-ambiguous fails and binder-fixed returns.
7. Page source list vs actual corpus vocabulary are separate PAGE-WORDS and RECORD-FIXED-* and GROUND-* lists, compared in VOCABULARY-COMPARISON.json. Source candidates include deliberately overinclusive input-only/legacy words. User-selected labels are not protocol keywords.
Bounds: serial child runs under 1 GiB, 2s per input, 8MB file-stream cap. Never treat an incomplete receipt as passing. Unicode line separators are legal in names; split physical LF bytes, not Unicode string splitlines().
