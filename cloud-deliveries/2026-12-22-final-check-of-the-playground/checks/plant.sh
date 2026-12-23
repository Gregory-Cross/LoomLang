# the contributor's own test must fail when loom.js is wrong: three planted faults, one per copy
cd out/pl$1; node playground/test/compare.mjs --reference /home/box/evaluator | sed -n '/^Totals/,$p'; echo "exit ${PIPESTATUS[0]}"
