"""The input of a start document of program 20 as plain numbers. argv: start"""
import json, sys
d = json.load(open(sys.argv[1])); P = d["pool"]; t = P[d["admissions"][d["offered"][0]]][1]
print(*(P[x] for x in t[:3])); print(*(P[x] for x in P[t[3]][1]))
