#!/bin/sh
# The campaign of NOTES.md. Two of these can run at once: `sh campaign.sh numbers`, `sh campaign.sh fuzz`. Each step has its own time bound.
cd "$(dirname "$0")" || exit 1
case "$1" in
numbers)
  for c in gcc-asan clang-asan clang-msan; do timeout 900 python3 -B nat_check.py $c --seconds 150 --seed 7$(echo $c | wc -c); done
  timeout 900 python3 -B nat_check.py --plants
  for e in 1 2 3; do timeout 600 python3 -B reader_check.py $e gcc-asan 200 --seed 11; done
  for e in 1 2 3; do timeout 600 python3 -B reader_check.py $e clang-msan 100 --seed 12; done
  for e in 1 2 3; do timeout 600 python3 -B reader_check.py $e gcc-asan 100 --seed 13 --refuse; done
  for e in 1 2 3; do timeout 600 python3 -B reader_check.py $e gcc-asan 60 --seed 14 --mode development; done
  for e in 1 2 3; do timeout 900 python3 -B reader_check.py $e gcc-asan 0 --seed 15 --processes 1500; done
  for e in 1 2 3; do timeout 900 python3 -B reader_check.py $e clang-msan 0 --seed 16 --processes 500; done
  ;;
fuzz)
  for e in 3 2 1; do timeout 700 python3 -B reader_fuzz.py $e fuzz-asan 480 --refuse --seed 2; done
  for e in 3 2 1; do timeout 700 python3 -B reader_fuzz.py $e fuzz-msan 300 --seed 3; done
  for e in 3 2 1; do timeout 700 python3 -B reader_fuzz.py $e fuzz-asan 480 --seed 4; done
  for e in 3 2 1; do timeout 700 python3 -B reader_fuzz.py $e fuzz-asan 150 --refuse --seed 5 --mode development; done
  ;;
plants) timeout 1800 python3 -B reader_plants.py ;;
edges) for c in gcc-asan clang-msan; do timeout 900 python3 -B reader_edges.py $c; done ;;
times) timeout 3600 python3 -B reader_times.py --limit 12 ;;
*) echo "numbers, fuzz, plants, edges or times"; exit 2 ;;
esac
