## Linux author build (not the pinned Windows image)
Verify named public commit and exact input SHA-256 before using files.
Use official OCaml 4.14.1 and gcc (this run gcc 14.2.0).
The 0413 delivery supplies inspected stage.py and stage-probe.py,
compat.ml (List.find_index/filter_mapi) and build.sh. Copy these into
a new scratch delivery/ beside inputs/reference/ocaml/ exact sources.
Create prepare/staged/ and, for probe, probe/prepare/staged/.
Run python -B delivery/stage.py from scratch; use stage-probe.py
for probe (requires all three exact source-site table files).
Verify every raw and staged SHA against run.py locks before building.
Copy compat.ml to probe/delivery/ as well for the probe build.
Run timeout 180 bash delivery/build.sh <OCaml-prefix> <shared-lock>.
For probe, from probe/ run timeout 180 bash ../delivery/build.sh
<OCaml-prefix> <shared-lock> with absolute tool/lock paths.
build.sh takes flock, limits address space to 1GiB, compiles interfaces
before modules and links exact staged .cmx files in dependency order.
Do not invoke Windows-only run.py main or use Windows image pins.
Replay only hash-bound fixtures serially under memory/time/output caps.
Label run on Linux by Dot; record image/staged SHA, exit and each stream.
