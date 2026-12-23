# day-size runs: colour and raw meters on G(n,1/2) with growing n, joins of 5-cycles; one process at a time
M=$1; T=$2; P=$3
for n in 350 400 450 500 525 550 575 600; do for s in 1 2 3; do timeout 200 $M colour 4000 0 gnp $n 0.5 $s | sed 's/ local=.*//'; done; done
for n in 200 300 400 451; do for s in 1 2 3; do timeout 200 $M raw 4000 0 gnp $n 0.5 $s | sed 's/ local=.*//'; done; done
for k in 2 3 4 5 6 7 8 9 10; do python3 $P $k > $T/jb.txt; timeout 200 $M colour 4000 0 file:$T/jb.txt $((5*k)) 0 0 | sed "s/ local=.*//; s/file:[^ ]*/join-of-$k-five-cycles/"; done
echo END
