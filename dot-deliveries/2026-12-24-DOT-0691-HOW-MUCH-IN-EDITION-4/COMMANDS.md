1. Verify 1116 staged public-inputs inventory rows with Python SHA256 and exact bytes.
2. On own Linux scratch create source/reference/lean links to the exact staged E3 and E4 trees, plus code and olean directories. Use bound 0684 build.py unchanged (copy supplied here).
3. Invoke python -B build.py <scratch> <Lean4.34/bin/lean> <shared-lock> AllowanceTransfer691 LoomE4.Edition3.Real; dependencies recursively compiled from current source, -j1 -s65536, memory 8GiB, timeout150 sec, shared flock wait180sec. No cached external objects used.
4. Invoke the same wrapper CodeCount691. First attempt fails with arithmetic diagnostics; preserve exact draft and logs; R1 generalizes power to arbitrary natural q and passes. No change to program or proof assumptions.
5. Compute table arithmetic with exact integer formulas; no evaluator run. Source indices from exact named patches and prior deliveries; no unbound source. Assembled AllowanceIndex691.lean is a reading index NOT RUN together.
6. Produce input shards and output manifest last; verify local delivery.
