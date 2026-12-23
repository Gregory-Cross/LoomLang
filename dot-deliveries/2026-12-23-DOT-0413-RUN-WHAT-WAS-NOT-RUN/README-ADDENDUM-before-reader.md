## Linux author build (not the pinned Windows image)
1. Verify exact public commit and every file hash in the selected card.
2. Install the required free OCaml toolchain from its official distribution.
3. Run only the regular/probe staging functions of the bound run.py;
   do not invoke its Windows-only main. Match all raw source locks first.
4. For regular, remove probe regions exactly as run.py does; for probe,
   bind program-sites.json, admission-sites.json and guard-sites.json.
5. Check every staged source against REGULAR_SOURCES/PROBE_SOURCES
   (unchanged modules against SOURCE_LOCK and selected switch lock).
6. In an isolated build folder, compile exact .mli then .ml in dependency order:
   nat json json_in probe_switch core resolved_graph arithmetic program admission driver.
7. OCaml 4.14.1 needs the documented List.find_index/filter_mapi compatibility
   shim; compile it first and open Compat for these modules.
8. Link the .cmx files in that order, with Compat first. Record tool versions
   and SHA-256 of image/staged sources. Never substitute Windows image hashes.
9. Hold a shared build/run lock, limit child virtual memory and time/output,
   run counted program-stdin bytes or the exact bound suite arguments.
10. Verify exact fixture hashes; skip mismatches. Keep exit status, stdout,
    stderr and caps separate. Report run on Linux by Dot, not installed.
