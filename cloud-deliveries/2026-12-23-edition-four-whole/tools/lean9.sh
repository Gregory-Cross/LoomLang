# lean9.sh TREE LOG : the nine checks of reference/lean/E4, from what is there
cd $1/reference/lean/E4; export PYTHONDONTWRITEBYTECODE=1; : > $2
k() { n=$1; shift; s=$SECONDS; "$@" > /tmp/lean9.$$ 2>&1; e=$?; echo "$n exit $e $((SECONDS-s))s $(tail -1 /tmp/lean9.$$ | cut -c1-260)" | tee -a $L; }
L=$2
k 1-quotes python3 -B checks/quotes.py; k 2-pins python3 -B checks/pins.py; k 3-build python3 -B checks/build.py; k 4-compare python3 -B checks/compare.py; k 5-later python3 -B checks/later.py
k 6-edition3 python3 -B checks/edition3.py; k 7-statements lake env lean checks/Statements.lean; k 8a-loomE3 lake build @loomE3/LoomE3; k 8b-beside lake env lean checks/Beside.lean; k 9-testset python3 -B checks/testset.py
