. $1/env; cd $S; T=d/2026-12-24-bare-time/tools
if [ ! -d once ]; then git clone -q note once; (cd once; git config user.name x; git config user.email x@x; git apply --index $S/d/2026-12-24-short-run/patches/2-format-once.patch && git commit -qm once && echo applied); fi
grep -E "^(20|15|17|19)" lists/shelf.tsv > lists/rs.tsv; grep -E "^20" lists/long.tsv >> lists/rs.tsv
for p in 0 1; do python3 -B $T/make.py note record rec2 rs.tsv $p 2 & done; wait
for p in 0 1; do python3 -B $T/make.py once record once rs.tsv $p 2 & done; wait
ls exe/rec2 exe/once
