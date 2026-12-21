# Predictions before the portable replay

**PROPOSED.** Freeze the 108 fixtures in `FIXTURES.json`: 17 development requests, the same 17 in production mode, every unordered pair of row ordinals (66 swaps), and eight additional controls. These are not repository runs.

**INFERENCE.** From `compiler/m2/development/a1_recording.py:22–24`, all 17 requested pairs should clear development selection and none should clear production selection. A row swap should preserve each keyed value and the set of permitted pairs, but fail the ordered model at the first swapped position. A complete reversal of AG01's values should preserve its member set but change the exact tuple and fail that model.

**INFERENCE.** Before key-value conversion, a duplicate key, a duplicate member, and a Boolean as a plant should refuse. A new unique but stale digest should fail the exact set of starts, and deleting AG01's null should fail its exact tuple. Sending LET4's digest for an explicitly expected LET3 start should clear keyed selection of null but not the expected-start binding. The G08/CB3 crossed request should fail keyed selection.

**INFERENCE.** `CASES` should cover 10 rows and 15 of the 17 permitted pairs. LET3/null and LET4/null are the two missing selections. This is a prediction about that visible fixture loop only, not claims about repository or private tests in general.

**PROPOSED.** Clone is pinned to `928720a550f0a51cc93b88a417163b16562f5a94`. Read only the 15 named public inputs, parse two sources as AST data without imports or execution, and never follow any additional path printed by the sources. Run the standalone check serially, with a 1 GiB address-space ceiling and 20 s wall cap.
