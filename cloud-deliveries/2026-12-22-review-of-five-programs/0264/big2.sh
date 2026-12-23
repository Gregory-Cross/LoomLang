# more sizes near one day for the coloured program. usage: big2.sh METER
for n in 590 600 610 620; do for s in 4 5 6 7; do timeout 200 $1 colour 4000 0 gnp $n 0.5 $s | sed 's/ local=.*//'; done; done; echo END
