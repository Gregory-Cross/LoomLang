#!/bin/bash
set -e
T=$(cat q0650/workpath)
for f in Tariff646 Bit646 Vec646 Weight646 Pow646 Word646 WordScan646 WordProof646 PlainWord646 PlainPair646 PairLoop646 Blocks646 Plain646 Main646 Allowance13_646; do
  echo "START $f $(date -u +%FT%TZ)"
  bash q0650/lean.sh -o "$T/olean/$f.olean" "$T/$f.lean" > "q0650/terminal-assist/$f-R0.log" 2>&1 || { cat "q0650/terminal-assist/$f-R0.log"; exit 1; }
  echo "PASS $f $(date -u +%FT%TZ)"
done
