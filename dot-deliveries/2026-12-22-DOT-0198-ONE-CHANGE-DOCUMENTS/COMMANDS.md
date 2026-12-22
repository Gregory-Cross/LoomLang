# Commands and run limits

All paths relative to this new delivery directory unless noted. Public Git acquisition was in separate card scratch with git init --bare source.git, then a shallow pinned fetch of Gregory-Cross/LoomLang at 8d9c0dbb54df8e33312eb21a9e1a42c43fb7e1ca with no tags, git cat-file blob PIN:PUBLIC_PATH for each named input, and sha256sum -c over the 70 exact paths. The parent checked acquisition and all input seals; no source checkout or inherited code execution.

~~~sh
# Initial freeze, preserved exact first version:
sha256sum reader.py > READER-FREEZE.sha256
date -u +%FT%TZ > FREEZE-TIME.txt
cp reader.py reader_frozen.py
python --version > VERSION.txt
sha256sum reader_frozen.py > FROZEN-COPY.sha256
# Freeze base shapes before generation:
flock ../check.lock bash -c 'ulimit -v 1048576; python -B make_bases.py' > BASE-CHECK.log
sha256sum bases/*.json > BASE-FREEZE.sha256
date -u +%FT%TZ > BASE-FREEZE-TIME.txt
sha256sum PLACES.md > PLACES.sha256
date -u +%FT%TZ > PLACES-TIME.txt
# Cap wording-only corrections before run; revised reader.py + generator:
sha256sum reader.py generate.py > RUN-FREEZE.sha256
date -u +%FT%TZ > RUN-FREEZE-TIME.txt
flock ../check.lock bash -c 'ulimit -v 1048576; python -B generate.py' > RUN.log
flock ../check.lock bash -c 'ulimit -v 1048576; python -B select_examples.py' > COMPACT.log
~~~

No external library. Actual 3,157 byte recipes, 2,924,741 total raw bytes. Hard limit 5,000 documents and 5,000,000 total byte lengths, checked before each addition, with explicit CAPPED stop. The parser has a 1,000 decimal-digit conversion bound and 100,000 combined root-path visit bound. Neither bound was reached. The Python census uses one process at a time and does not import a compiler. For reconstruction, generate.py requires just the four delivered bases plus reader.py; make_bases.py additionally requires the three named pinned source inputs. Reader input is logical document bytes, not a live image transport.

The generated full table and digests are deterministic, UTF-8 LF. Each table line corresponds to the digest line with the same id. The compact example selection is a deterministic separate read of the table, with an elementary pairing lower-bound verification.

The independent helper's unchanged 46-control script was recovered and rerun (CROSSCHECK.log) from the common scratch parent:
~~~sh
flock q0198/check.lock bash -c 'ulimit -v 1048576; python -B q0198/delivery/crosscheck.py'
# inside delivery:
sha256sum -c FROZEN-COPY.sha256 PLACES.sha256 BASE-FREEZE.sha256 RUN-FREEZE.sha256
~~~
