Sources: copy answer.py from named 0391 delivery, baseline.py from named 0406 corrected.py, verify against INPUT_BINDINGS (exact bytes). Parent validated all public source bindings at intake. Run commands from scratch root:
- `flock -w 180 loom-workshop-r5/build.lock bash -c 'ulimit -v 4194304; timeout 180s python -B q0448/delivery/panel.py'`
- `flock -w 180 loom-workshop-r5/build.lock bash -c 'ulimit -v 4194304; timeout 90s python -B q0448/delivery/boundary.py'`
- `flock -w 120 loom-workshop-r5/build.lock bash -c 'ulimit -v 4194304; timeout 30s python -B q0448/delivery/review_check.py'`
- `python -B q0448/delivery/unpack.py NEW-DIRECTORY` (must not exist).
All tests ran in order, no other heavy lane under the lock, 4GiB virtual-memory bound. Freeze files retain pre-run code and page hashes; supplement freezes before their own runs. No actual native compiler or installed image used.
