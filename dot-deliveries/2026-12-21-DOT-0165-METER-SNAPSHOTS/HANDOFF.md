Status: SEALED — bounded Loom meter author desk evidence.

Author work observed start UTC: 2026-12-21T23:08:12,467278047+00:00 (first brief/read command); packet assembly UTC: 2026-12-21T23:11:38,399525379+00:00.
Scope: card 0165 at its exact public pin; author helper q0165 at Max. Parent verifies delivery separately. No outside reviewer contacted, production source edited, native probe run, or main write.
Agreements: all 1,750 serial merges with fresh/retained A/B/C observations; 15,750 payments, 236,250 retained inspections. Eight altered rules detected; two content-equivalent variations intentionally indistinguishable. No reached cap.
Verification (from this folder): `ulimit -v 1048576; python3 -B check_snapshots.py --verify SNAPSHOTS.json; python3 -B audit_snapshots.py SNAPSHOTS.json`.
Lessons: A free event on a running zero balance is not a free event submitted after a stop. Accounting equality alone cannot test callback liveness or an old snapshot.
New ideas: Keep one retained initial zero-budget stop option and one retained paid balance, then create a separate meter. These two cheap controls distinguish lazy observation, in-place update and reset-on-create without checking host identity.
