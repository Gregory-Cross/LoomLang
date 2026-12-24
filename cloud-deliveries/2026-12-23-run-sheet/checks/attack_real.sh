S=$PWD; EV=$S/loom-linux/evaluator; D=$S/work/docs/start; N="python3 new/run_sheet.py"; O="python3 old/run_sheet.py"; A="{key} {observer} program-stdin {bytes}"
rm -rf atk/r; mkdir -p atk/r/small; mount -t tmpfs -o size=100k none atk/r/small || echo no mount
cut2() { head -2 | cut -c1-170; }
echo "== full disk: folder on it, new"; $N run $D/no-solution.json atk/r/small/a $EV 2>&1 | cut2; ls -s atk/r/small/a; $N check atk/r/small/a 2>&1 | cut2; rm -rf atk/r/small/*
echo "== full disk: temporary files on it, new"; TMPDIR=$S/atk/r/small $N run $D/no-solution.json atk/r/b $EV 2>&1 | cut2; $N check atk/r/b 2>&1|cut2; rm -rf atk/r/small/*
echo "== full disk, old"; $O run atk/r/small/a $D/no-solution.json ordinary -- $EV $A 2>&1 | cut2; ls -s atk/r/small/a; rm -rf atk/r/small/*
echo "== full just at the sheet, new: room for the three files only"; for k in 80 84 88 92; do rm -rf atk/r/small/*; head -c ${k}k /dev/zero > atk/r/small/fill; $N run $D/first.json atk/r/small/a $EV 2>&1 | cut2; echo "exit ${PIPESTATUS[0]}"; ls -s atk/r/small/a | tr '\n' ' '; $N check atk/r/small/a 2>&1 | cut2; done
umount atk/r/small
echo "== memory limit 60 MB on the evaluator"; for v in 6000 9000 20000; do (cat > atk/r/lim.c <<C
#include <sys/resource.h>
#include <unistd.h>
#include <stdlib.h>
int main(int c,char**v){struct rlimit r={${v}L*1024,${v}L*1024};setrlimit(RLIMIT_AS,&r);execv("$EV",v);return 9;}
C
gcc -o atk/r/lim$v atk/r/lim.c); $N run $D/no-solution.json atk/r/m$v atk/r/lim$v 2>&1 | cut2; done
echo "== stack limit"; ( ulimit -s 100; $N run $D/no-solution.json atk/r/st $EV 2>&1 | cut2 )
echo "== the wrapper above is a program that starts another one: the sheet names the wrapper"; sha256sum atk/r/lim20000 | cut -c1-20; grep -A2 program atk/r/m20000/run.json | tail -1
echo "== folder used twice"; $N run $D/first.json atk/r/x $EV >/dev/null; $N run $D/first.json atk/r/x $EV; ( $N run $D/first.json atk/r/y $EV 2>&1 | head -1 | cut -c1-90 )& ( $N run $D/first.json atk/r/y $EV 2>&1| head -1 | cut -c1-90 )& wait
echo "== records swapped between two runs of twins"; sed 's/"five": 5/"five": 6/' $D/first.json > atk/r/six.json; $N run atk/r/six.json atk/r/z $EV | cut2; cp atk/r/z/record.jsonl atk/r/y/; $N check atk/r/y; cp -r atk/r/x atk/r/w; cp atk/r/z/start.json atk/r/w/; $N check atk/r/w
echo "== line ends changed by a tool"; cp -r atk/r/x atk/r/v; sed -i 's/$/\r/' atk/r/v/start.json; $N check atk/r/v; cp -r atk/r/x atk/r/u; sed -i 's/$/\r/' atk/r/u/run.json; $N check atk/r/u | cut2
echo "== sheet cut short / other verdict written in / of another run"; for k in 100 700 805; do cp -r atk/r/x atk/r/t$k; truncate -s $k atk/r/t$k/run.json; $N check atk/r/t$k; done; cp -r atk/r/m6000 atk/r/s; sed -i 's/unfinished/finished/' atk/r/s/run.json; $N check atk/r/s;  cp atk/r/z/run.json atk/r/x/; $N check atk/r/x
echo "== scripts, folders, nothing"; printf '#!/bin/sh\nexec %s "$@"\n' $EV > atk/r/ev.sh; chmod +x atk/r/ev.sh; $N run $D/first.json atk/r/sc atk/r/ev.sh; $N run $D/first.json atk/r/sd atk; $N run $D/first.json atk/r/se evaluator; $N run nothing atk/r/sf $EV; $N run $D/first.json atk/r/sg $D/first.json; echo "== a name on the PATH is not looked up"; (cd loom-linux; python3 ../new/run_sheet.py run $D/first.json ../atk/r/pa evaluator | cut2 )
