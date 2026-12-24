S=$1; P=$S/d/2026-12-23-edition-four/patches; g() { git config user.name Claude; git config user.email noreply@anthropic.com; }
rm -rf $S/x4 $S/x5 $S/x6; git clone -q $S/tr/t4 $S/x4; cd $S/x4; g; git apply --index $S/d/2026-12-23-evaluator-next/patches/main/seven-evaluator.patch; git commit -qm "4 and the seven"
git clone -q $S/x4 $S/x5; cd $S/x5; g; git apply $S/w/map-src.patch; sed -i 's/^module By_name = Map.Make (String)$/module By_name = struct include Map.Make (String) end/' reference/ocaml/src/program.ml
python3 -B $S/d/2026-12-23-evaluator-next/tools/repin.py $S/x4 $S/x5 | tail -1 | cut -c1-80; git add -A; git commit -qm 5; git apply --index $S/w/6-kept.patch; git commit -qm 6
git fetch -q $S/tr/t6 HEAD; git diff --binary --full-index FETCH_HEAD HEAD > $S/order/1-evaluator.patch; git diff --stat FETCH_HEAD HEAD | cat
for i in 2 3 4 5 6 7 8; do git apply --index $P/$i-*.patch || echo BAD $i; done; git commit -qm "2 to 8"; git fetch -q $S/tr/e6 HEAD
git diff --binary --full-index HEAD FETCH_HEAD -- . ':!compiler/m2/development/stream_reference.py' > $S/order/9-decisions-and-set.patch
