Run on Linux by Dot, Lean 4.34.0 core. Common heavy lock, ulimit -v 8388608, timeout 120 per lean, -j1 -s131072. Verify 238 public hashes and compare reused E3 plus 13 prior proof source files byte-for-byte. LEAN_PATH includes scratch and previous verified caches.
- compile OuterGuards.lean (outer-final.log)
- compile ArrayGuards.lean (array-r1.log)
- compile FiniteGuards.lean (finite-final.log, successful finite portion)
- compile ShelfSound.lean (sound-r2.log)
- check actual Controls.lean (controls.log)
- make_patch.py constructs namespaced repository files and sharded patches; git apply --check on untouched bound input tree.
- check_patch.py builds each patch module in scratch (patch-build-final.log).
No root/main writes, no source changes to pinned files. See ATTEMPTS.md for earlier failed drafts; final successful logs are authoritative.
Patch module cache: symlink each verified old E3 .olean file under LoomE3 into the separate scratch patch-olean tree, preserving paths, then call check_patch.py on patchsrc/reference/lean/E3 with Lean executable and patch-olean destination; LEAN_PATH also contains the verified prior cache. This is only scratch module lookup, no symlinks in delivery.
