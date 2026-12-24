# Reader 2 — original-control final retest

Revised checker.py SHA256 58f8d1c7936c24acf34e37490ab6c4451223885951d0739e6ec282d164c1627a; original unchanged reader2-probe.py SHA256 ba2bad1082fc63270baaabedd1e680ef49e7a2ea66119260435da7aef6e9f215.

Command: python -B q0565/reader2-probe.py

| Original synthetic control | Revised outcome |
| --- | --- |
| Correct lexical instance text 9f169bd8d0ee1928eec56f2f638c29b63d272099700999106193f50c38711770 | YES, ordinary result 2 |
| Wrong lexical instance text b2866d2c1444268487df2b68b1053e67489550b5d509d1050d04da47a5c9e863 | NO at source: Reject: physical lexical binder |

Both expected discriminating outcomes independently reproduced. The original wrong text previously got YES and result 9. Thus the precise standalone checker defect is corrected for this pair.

Scope: this reader did not independently check authoritative E3 admission of the original synthetic shared-branch source, which the lead reports outside it. This is a regression control at the standalone checker boundary, not proof of a false YES within the admitted contract. Separate admitted repeated-primitive cases, broader adversarial discovery, native C and actual records NOT RUN by this reader. PASS for the original pair only.
