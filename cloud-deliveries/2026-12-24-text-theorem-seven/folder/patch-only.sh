#!/bin/bash
# after a change of README.md or THEOREMS.md alone (say, the two placeholder lines): the patch again, nothing built.   patch-only.sh TREE
sed -n '/^set -eu/,/^\. /p;/^TREE=/p;/^echo "3 /,/^sha256sum/p' "$(dirname "$0")/make.sh" > /tmp/patch-only.$$
bash /tmp/patch-only.$$ "$1"; rm -f /tmp/patch-only.$$
