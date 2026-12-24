cd $S
for f in p50 dot50 p100 dot100; do
  python3 -c "import json;d=json.load(open('$f.json'));json.dump(d['A'],open('runs/$f-A.in','w'));json.dump(d['lucas'],open('runs/$f-L.in','w'))"
  python3 ev/measure.py A/d/program.json runs/$f-A.in --W 1000000000000 --C 1000000000000 --kind value --profile a4-pair --timeout 1800 --out runs/$f-A.json
  python3 ev/measure.py pbase/reference/lean/E4-shelf/data/program-08.json runs/$f-L.in --W 1000000000000 --C 1000000000000 --kind prime --profile a4-pair --timeout 1800 --out runs/$f-L.json
done
python3 -c "import json;d=json.load(open('dot200.json'));json.dump(d['A'],open('runs/dot200-A.in','w'))"
python3 ev/measure.py A/d/program.json runs/dot200-A.in --W 1000000000000 --C 1000000000000 --kind value --profile a4-pair --timeout 3000 --out runs/dot200-A.json
echo ALLDONE
