Public literature search and exact source/result URLs: LITERATURE.md. No external code run.
Initial math panel command (first attempt /usr/bin/time unavailable; Python never started):
( ulimit -v 262144; ulimit -t 60; /usr/bin/time -f 'elapsed=%e peak_KiB=%M exit=%x' timeout 60s python -B q0719/delivery/check.py )
Successful run:
( ulimit -v 262144; ulimit -t 60; time timeout 60s python -B -c 'import runpy,resource; runpy.run_path("q0719/delivery/check.py",run_name="__main__"); print("peak_KiB",resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)' )
Separate cited-only C7 supplement used same command replacing check.py with c7_source_check.py. No concurrent heavy run; both subsecond. File hashes via hashlib.sha256; manifest shards generated from root public-inputs.json and staged bytes. Source-table comparisons on existing lists, hand arithmetic.
