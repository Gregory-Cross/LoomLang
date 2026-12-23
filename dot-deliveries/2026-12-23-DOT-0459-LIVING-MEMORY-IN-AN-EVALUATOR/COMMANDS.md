Linux by Dot, standard-library Python. All substantive engines ran sequentially with a shared flock timeout 90s, wall timeout 40/45s per program and virtual address ceiling 4,194,304 KiB. No bound hit. From delivery directory:
    flock -w 90 ../../loom-workshop-r5/build.lock bash -c 'ulimit -v 4194304; timeout 40 python -B draw.py > draws.jsonl && timeout 40 python -B model.py < draws.jsonl > first.jsonl'
    flock -w 90 ../../loom-workshop-r5/build.lock bash -c 'ulimit -v 4194304; timeout 45 python -B reader.py < draws.jsonl > second.jsonl'
    flock -w 90 ../../loom-workshop-r5/build.lock bash -c 'ulimit -v 4194304; timeout 45 python -B check.py > CHECK.log'
Parsed comparisons preserve both raw datasets; COMPARE.log reports exact object comparisons, not byte-for-byte official wire. check.py imports sealed 0344 model from staged inputs, no public build. All input SHA-256 checked against public manifest before use (176 entries). No external tools installed.
Python 3.12.16
