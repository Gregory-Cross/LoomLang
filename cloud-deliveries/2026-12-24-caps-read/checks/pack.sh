#!/bin/sh
# pack.sh CLONE OUT: the last five commits as patches, with their messages
cd "$1" || exit 1; i=5
for n in 41-cap-23 42-cap-10 43-cap-25 44-print-the-cap 45-words; do j=$((i-1)); git diff --full-index --binary HEAD~$i HEAD~$j > "$2/$n.patch"; git log -1 --format=%B HEAD~$j | sed -e :a -e '/^\n*$/{$d;N;ba' -e '}' > "$2/$n.msg"; i=$j; done
cd "$2" && sha256sum 4*.patch 4*.msg > SHA256SUMS
