for i in $(seq 0 15); do for o in ordinary linked-exact; do
 flock -w 90 loom-workshop-r5/build.lock bash -c 'ulimit -v 4194304; timeout 125 python -B q0574/delivery/extra.py q0574 "$@"' _ "$i" "$o" >>q0574/extra.jsonl 2>>q0574/extra.err
 echo "$i $o $?" >>q0574/extra.status
done; done
