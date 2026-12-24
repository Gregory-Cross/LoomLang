Python3.12.16 Linux by Dot; q0550 cached reference exact source-matched OCaml4.14.1, bound linux-quickstart.py source locks; no new install or native C compiler used. All heavy runs under workshop flock; ulimit -v4194304; panel time cap120s each chunk, reference timeout10s and file size8MB.
- python -B panel.py INPUT_ROOT SCRATCH REFERENCE stored
- for lo=0,100,..900: python -B panel.py INPUT_ROOT SCRATCH REFERENCE lo-hi, release lock each100.
- python -B repo_panel.py INPUT_ROOT SCRATCH REFERENCE
- python -B failure_panel.py INPUT_ROOT SCRATCH REFERENCE (model-only surrogate, not original text)
- python -B faults.py CARDROOT (controlled C text/record mistakes)
- blind_make.py creates independent offer+text examples under scratch; no raw event bytes delivered.
Frozen scripts and logs incl first measured stored+25 panel. No Git writes.
