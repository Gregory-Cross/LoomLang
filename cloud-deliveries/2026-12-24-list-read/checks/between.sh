# the quick checks after each step of the list: between.sh PART PARTS CLONE   (part 0 to PARTS-1; CLONE is what apply.py made)
d=$(mktemp -d); git clone -q --shared "$3" $d/r; cd $d/r; i=0
for c in $(git rev-list --reverse 245002522a91d8e6eb3c36109ffcab9914420c83..HEAD); do i=$((i+1)); [ $((i % $2)) = $1 ] || continue; git checkout -q $c; r=""
 for x in "E3 pins" "E3 quotes" "E4 pins" "E4 quotes" "E4 edition3"; do set -- $1 $2 $x; ( cd reference/lean/$3; [ -f checks/$4.py ] || exit 0; python3 -B checks/$4.py >/dev/null 2>&1 ) || r="$r $3/$4"; done
 python3 -B - <<'P' || r="$r catalogue"
import json,hashlib,re,sys
from pathlib import Path
c=Path('examples/catalogue.json').read_bytes(); t=Path('examples/run.py').read_text(encoding='utf-8')
ok=hashlib.sha256(c).hexdigest() in t
for r in json.loads(c):
    f=Path('examples')/r['name']; ok&=hashlib.sha256((f/'program.json').read_bytes()).hexdigest()==r['program_sha256'] and hashlib.sha256((f/'answers.json').read_bytes()).hexdigest()==r['answers_sha256']
sys.exit(not ok)
P
 echo "$i $(git log -1 --format=%s | cut -c1-60) | ${r:-ok}"; done; rm -rf $d
