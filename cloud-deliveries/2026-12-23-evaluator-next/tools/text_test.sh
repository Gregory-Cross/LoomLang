#!/bin/sh
# text_test.sh OLD NEW WORK: two folders of staged sources (build.py's OUT) and an empty folder
set -e; T=$(cd "$(dirname "$0")" && pwd); A=$(cd "$1" && pwd); B=$(cd "$2" && pwd); mkdir -p "$3"; cd "$3"
for x in Old:$A New:$B; do m=${x%%:*}; d=${x#*:}; { echo "module Nat = struct"; cat $d/nat.ml; echo "end module Json = struct"; cat $d/json.ml; echo end; } > $(echo $m | tr ON on).ml; done
cp $T/text_test.ml .; ocamlopt -w -a -o text_test old.ml new.ml text_test.ml; ./text_test
