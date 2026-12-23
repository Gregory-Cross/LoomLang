"""count.py DIR_0435 IMAGE: is the number of paid events of the matrix check a formula in N? 97N^2+160N+73 from their N = 2, 8, 32; tried on 1, 3, 5, 13."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent)); sys.path.insert(1, sys.argv[1])
import checker as K, json, tempfile, random; from stream import go
r = random.Random(1)
for n in (1, 3, 5, 13):
    A, B = ([[r.randrange(256) for _ in range(n)] for _ in range(n)] for _ in 'AB'); C = [[sum(A[i][k]*B[k][j] for k in range(n)) for j in range(n)] for i in range(n)]
    P = K.Program('a4-pair'); P.common(); P.matrix(n); d = P.document([A, B, C, [sum(x << 22*i for i, x in enumerate(q)) for q in B]], f'm{n}', 10**12, 10**10)
    with tempfile.NamedTemporaryFile('wb', suffix='.json') as f: f.write(K.enc(d)); f.flush(); g = go(sys.argv[2], f.name)
    print(n, 'answer', g['result'], 'events', g['E'], 'formula', 97*n*n + 160*n + 73, 'W', g['W'], g['err'])
