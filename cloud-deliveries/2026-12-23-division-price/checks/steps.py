"""Draws pairs up to 300 digits, lets steps.c take the steps, and checks answers and counts against Python's integers."""
import random, subprocess, sys
exe, N = sys.argv[1], int(sys.argv[2]); R = random.Random(20261223)
def num(w):
    k = R.random()
    return (1 << w-1) if k < .1 else (1 << w)-1 if k < .2 else R.getrandbits(w) | 1 << w-1 if k < .9 else (1 << w-1) | R.getrandbits(max(1, w//3))
pairs = []
while len(pairs) < N:
    b = R.randint(1, 300); a = b if R.random() < .15 else R.randint(b, 300); d = num(b)
    pairs.append((num(a) if R.random() < .8 else max(1 << a-1, d*(num(a-b+1) >> 1) + R.randrange(d)), d))
    if pairs[-1][0].bit_length() < d.bit_length() or pairs[-1][0].bit_length() > 300: pairs.pop()
text = "".join(f"{n:b} {d:b}\n" for n, d in pairs); ran = 0
for kind in 0, 1, 2:
    for keep in 0, 1:
        for strict in ((0, 1) if kind else (0,)):
            out = subprocess.run([exe, "drawn", str(kind), str(keep), str(strict)], input=text, capture_output=True, text=True, check=True).stdout.split("\n")[:-1]
            assert len(out) == N
            for (n, d), line in zip(pairs, out):
                q, r, z, acts, m = line.split(); a, b = n.bit_length(), d.bit_length(); B, K = b+1, a-b+1; ran += 1
                assert (int(q, 2), int(r, 2)) == divmod(n, d) and int(z, 2) == n*d
                one = [B+K*(3*B+1)+b, 2*B+K*(B+1)+b, B+K*(B+1)+b][kind] + (strict if kind else 0)
                assert int(acts) == (one+a+4 if keep else 2*one+3) and int(m) == (a*b+2*(a+b) if keep else 2*(a*b+a+b))
print(f"drawn to 300: {N} pairs, {ran} runs, every answer and count right; widths equal in {sum(n.bit_length()==d.bit_length() for n,d in pairs)}")
