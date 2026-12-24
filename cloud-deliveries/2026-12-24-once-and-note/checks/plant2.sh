n=$1; cd $S; python3 t/plant2.py $n > t/plant-$n.txt || exit 1
TAG=ask-p-$n EXTRA="-include $S/t/ask.h" PUT=$S/t/ask.o python3 t/mk.py p-$n thirty gcc 0 1
for c in "turn thirty 0 3" "turn thirty 1 3" "limit thirty 0 1"; do set -- $c; echo "$1: $(timeout 100 python3 t/$1.py $2 $3 $4 ask-base ask-p-$n | grep -o 'bad [0-9]*$')" >> t/plant-$n.txt; done
echo "grow: $(timeout 100 python3 t/limit.py thirty 13 30 ask-base ask-p-$n grow | grep -o 'bad [0-9]*$')" >> t/plant-$n.txt; cat t/plant-$n.txt | tr '\n' ' '; echo
