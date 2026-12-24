cd $1; T="python3 -B development/long_rows_test.py"
try(){ cp $1 /tmp/k; python3 - "$1" "$2" "$3" <<'P'
import sys;p,a,b=sys.argv[1:];t=open(p,encoding='utf-8').read();assert t.count(a)==1,(a,t.count(a));open(p,'w',encoding='utf-8').write(t.replace(a,b))
P
$T >/tmp/o 2>&1 && echo "UNSEEN $2" || echo "noticed: $2"; cp /tmp/k $1; }
try development/long_rows.py 'self.owners += len(record["selected"]["substitution"])' 'pass'
try development/long_rows.py '1 + len(made.get("natural_stages", ()))' '1'
try development/long_rows.py ' + (divides and not zero)' ''
try development/long_rows.py 'v[2] == "0" for v' 'v[2] == "1" for v'
try machine/a1_emit.py ',"E4-A4-LONG":"a4-pair"' ''
try integration/p2_runs.py ', "E4-A4-LONG": "a4-pair"' ''
