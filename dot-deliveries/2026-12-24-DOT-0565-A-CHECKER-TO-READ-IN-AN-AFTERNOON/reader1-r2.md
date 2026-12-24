# 0565 R2 independent reader 1 bounded retest

**PASS for original counterexample and healthy controls.** Revised checker.py SHA58f8d1c7936c24acf34e37490ab6c4451223885951d0739e6ec282d164c1627a, 799 lines. Original probe-r1 preserved; rerun script probe-r2.py differs only the candidate SHA assertion and was frozen before execution in reader1/r2-plan.sha256. No author tests, fresh attacks, other source or proof inspection. Exact same hand start, source digest, correct and altered arm labels, both observers.

- Healthy ordinary: yes; binder d.r.b0 in both analysis-select and branch local, result7, six lines, exact same predicted record SHA96cf206fd2945bda44bb8ac93551b2164ffdd1a9232b6298fa67c8ab1a48dfa8.
- Healthy linked-exact: yes; correct binder, result7, debit[1,0] / available[97,100], six lines. Unchanged SHA62143942d8bab043af4d5d9c72137c0df248dcb429f32ed47de4c67d3c244267.
- Altered arm label d.other.b0: both observers no, source phase Reject “analysis tags/binder labels”. Same safe diagnostic hash c39eae2f4c5af7e61bc42429086c2dda0f0bd849b7adc47abd84e737abec5f26. No affirmative record.
- Inspect only repaired locus: line186 now compares full ordered arm label vector to source definition/site/branch position alongside tag checks. This directly closes the tested gap.

Actual safe log reader1/probe-r2.log SHA16db878689d48d1fdaef0abc202a3ac8b68f99749b438a8eb1622a129299166b. Shell wall0.153s. Both original healthy records byte-identical by digest; both original wrong YES now refused. No wider completeness or runtime proof, no native compilation/actual evaluator comparison, no new scope review: this is regression retest of the specific independent finding only. Original RETURN preserved in reader1.md.
