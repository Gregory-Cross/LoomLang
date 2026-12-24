# readers.sh TREE : all that came from the independent reader
. ~/.lp; cd $1; for p in own-stop judges-and-pins; do git apply $S/reader-work/$p.patch || exit 1; done; python3 $S/tools/after_reader.py . && python3 $W/tools/seal.py .
