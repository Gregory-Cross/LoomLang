S=$1; export PATH=$S/lean/lean-4.34.0-linux/bin:$PATH
cd $S/b/reference/lean/E4 && (time lake build LoomE4.Decode LoomE4.Total LoomE4.Run) > $S/pieces-base.log 2>&1 || { echo base failed; tail $S/pieces-base.log; exit 1; }
L=$(lake env printenv LEAN_PATH)
rm -rf $S/pc; mkdir -p $S/pc/o; cd $S/pc
for n in 0652 0656 0661 0666; do for f in $S/p/$n/dot-deliveries/*/proofs/*.lean; do m=$(basename $f); if [ -e $m ]; then cmp -s $m $f || echo "DIFFERENT COPIES $m"; else cp $f .; fi; done; done
echo "modules $(ls *.lean | wc -l)"
done=" "
while :; do left=0; prog=0
 for f in *.lean; do m=${f%.lean}; case "$done" in *" $m "*) continue;; esac
  ok=1; for i in $(grep '^import' $f | awk '{print $2}'); do [ -e $i.lean ] && case "$done" in *" $i "*) ;; *) ok=0;; esac; done
  [ $ok = 1 ] || { left=1; continue; }
  s=$(date +%s.%N); LEAN_PATH=$L:$S/pc/o timeout 300 lean -s65536 -o o/$m.olean $f > $m.log 2>&1; r=$?
  echo "$m exit $r $(echo "$(date +%s.%N)-$s" | bc | cut -c1-5)s errors $(grep -c 'error' $m.log) sorry $(grep -c sorry $m.log)"
  done="$done$m "; prog=1
 done; [ $left = 0 ] && break; [ $prog = 0 ] && break; done
