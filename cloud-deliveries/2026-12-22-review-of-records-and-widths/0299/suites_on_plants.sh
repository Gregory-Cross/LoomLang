# Which planted evaluators do the 13 bound suites of run.py notice? usage: suites_on_plants.sh REPOSITORY RUN_SUITES.py PLANTS_FOLDER
for p in "$3"/*/; do printf '%s: ' "$(basename "$p")"; python3 -B "$2" "$1" "$p/evaluator" | awk '/BAD/{printf "%s ",$1;n++} END{print (n?"":"no suite notices")}'; done
