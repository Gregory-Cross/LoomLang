cd $S
while ! grep -q ALLDONE runs/runA.log; do sleep 20; done
for n in 32 128 512; do for k in sat unsat; do
python3 ev/measure.py B/d/measurement/fold-e4.json runs/b$n-$k.in --W 1000000000000 --C 1000000000000 --kind value --profile a4-pair --timeout 1800 --out runs/b$n-$k.json
done; done
echo BDONE
