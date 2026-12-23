"""Lead reviewer: the saving from the operands alone, with my own price of mul."""
import csv
b = lambda x: max(1, x.bit_length())
def mul(x, y): a, c = b(x), b(y); return 2 * (a + c) + 8 * b(2 * (a + c + 2)) + 2 * (a * c + a + c)
r = [{k: int(v) if k in "xyWCE" or k == "times" else v for k, v in q.items()} for q in csv.DictReader(open("products.tsv"), delimiter="\t")]
n = sum(q["times"] for q in r); old = sum(q["W"] * q["times"] for q in r); new = sum(mul(q["x"], q["y"]) * q["times"] for q in r)
c = sum((q["C"] - b(q["x"] * q["y"])) * q["times"] for q in r); trivial = sum(q["times"] for q in r if min(q["x"], q["y"]) < 2)
print(n, "products, with a factor 0 or 1:", trivial, "; W saved", old - new, "of 731802 =", round(100 * (old - new) / 731802, 2), "%; C saved", c)
