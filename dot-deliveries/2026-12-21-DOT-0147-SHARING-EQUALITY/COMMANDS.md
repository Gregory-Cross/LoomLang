# Reproduce the bounded model

The successful public input extraction (Git 2.56.1) used a fresh public-only, non-checkout clone. The four `git show` outputs are the only source files the checks read. Nothing is built, executed, or imported from the repository. In a scratch parent directory with this bundle in `delivery/`:

```sh
git clone --no-checkout --depth 1 --filter=blob:none \
  https://github.com/Gregory-Cross/LoomLang.git public
# If the live default has advanced, fetch exactly the public pin before extracting:
# git -C public fetch --depth 1 --filter=blob:none origin 928720a550f0a51cc93b88a417163b16562f5a94
rev=928720a550f0a51cc93b88a417163b16562f5a94
git -C public cat-file -t "$rev"    # require "commit"
for path in compiler/VALUES.md compiler/src/value.ml compiler/src/value.mli compiler/fixtures/boundaries/value_counts.ml
do
  mkdir -p "pin-inputs/$(dirname "$path")"
  git -C public show "$rev:$path" > "pin-inputs/$path" || exit 1
done
(cd pin-inputs && sha256sum -c <<'SUMS'
cea9e22c062ae950aad5d1faf7be72965a7147f18bb8189ad5b7e12143d621c5  compiler/VALUES.md
9266d20ca8f273e09ec7fd0c5c8dfb98f5fa3654620940162ef78c2f3d39b057  compiler/src/value.ml
95ba1b92b0887da089bdfa7e5fc3e2bfc882f0ebdfaba7bce17de49552e5b6a5  compiler/src/value.mli
e9e8bc3714d0ea315f84a20d0a1cb0a93c18b83c613f8d86dbb23958ba40eafb  compiler/fixtures/boundaries/value_counts.ml
SUMS
) || exit 1
```

Run the checks one at a time in a writable **copy** of the delivery directory under that scratch parent, preserving the original evidence bytes. The first script repeats SHA-256 checks on the four files before calculations and regenerates `SHARING.json` and `PAIRS.tsv.gz`. The second reads the serialized table without importing the first. Both enforce hard and soft virtual-memory ceilings in-process.

```sh
cd delivery
(ulimit -v 1048576; export LC_ALL=C.UTF-8; python3 -I -B CHECK_SHARING.py ../pin-inputs) || exit 1
(ulimit -v 1048576; export LC_ALL=C.UTF-8; python3 -I -B CHECK_PAIR_TABLE.py) || exit 1
```

The successful runs used CPython 3.12.16, standard library only. The main checker marks a reached construction, storage or comparator visit cap `CAPPED` and exits 2. No cap was reached. Additional native and cross-store selections are not inferred from completed work. Source-related line numbers and witnesses are in REPORT; unlisted paths in those sources were not opened.

## Pair table format

`PAIRS.tsv.gz` is gzip-compressed UTF-8 TSV (LF), one header plus 131,072 rows. Column order: `store, left_id, right_id, equal, first_mismatch_path, visits`. Store `F` was built in increasing word ID, `R` in decreasing word ID; rows in **both** are ordered by increasing left then increasing right ID. IDs are decimal integers 0–255; the eight binary digits from most significant to least give the word (0 = A, 1 = B). Equality is 0 or 1. The path is exactly three 0/1 characters for unequal roots and `-` when equal. The ledger is 313,101 compressed bytes, with no source code or individual host addresses in its rows. The no-model reader can also be run by itself against the original table.
