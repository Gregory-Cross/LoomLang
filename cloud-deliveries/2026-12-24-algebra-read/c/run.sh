# run.sh GROUP: the old reader, that of 0652, mine; each twice, the second time in the other order
D=$(dirname $(realpath $0)); g=$1; shift
for x in old1 his1 new1 new2 his2 old2; do case $x in old*) B=$D/old/E4;; his*) B=$D/tree/reference/lean/E4;; *) B=$D/m2/E4;; esac
 $B/.lake/build/bin/beside652 $D/docs/$g $@ > $D/out/$g.$x 2> $D/out/$g.$x.ns; done
for x in his1 new1; do cmp $D/out/$g.old1 $D/out/$g.$x && echo "$g $x same bytes $(wc -c < $D/out/$g.$x)"; done
