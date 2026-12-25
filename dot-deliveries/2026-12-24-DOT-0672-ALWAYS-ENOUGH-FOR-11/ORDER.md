# Dependency order and proof obligations (static census, before final proof updates)

Self-recursive calls are excluded from topological dependencies. Polynomials list constant/M/M² coefficients; they bound abstract charged sites if loop/width/actual semantics premises discharge. Every external recursive entry starts at 0; no branch maximum presumes acceptance. Proof standing updated at seal.

| Body | Calls (nonself) | Loop counter / bound | Abstract count coefficients | Kernel source allowance standing |
|---|---|---|---|---|
| eq | — | — | [4] | PASS exact typed, this card |
| le | — | — | [4] | PASS exact typed, this card |
| natok | le | — | [7] | PASS prior bound evidence, not replayed |
| lt | — | — | [4] | PASS exact typed, this card |
| edgeValid | eq, lt | — | [27] | PASS exact typed, this card |
| edgesValid | edgeValid | i / m | [42, 42] | PASS exact typed, this card |
| ownerRow | eq, le, lt | — | [31] | OPEN; paper width/count only |
| ownerRows | ownerRow | i / n | [47, 47] | OPEN; paper width/count only |
| branchLoop | lt, eq | i / bn | [42, 42] | OPEN; paper width/count only |
| incident | eq | — | [28] | OPEN; paper width/count only |
| pathSteps | lt, eq, incident | i / len | [120, 120] | OPEN; paper width/count only |
| pathCheck | eq, lt, le, pathSteps | — | [197, 120] | OPEN; paper width/count only |
| paths | pathCheck | i / pn | [225, 345, 120] | OPEN; paper width/count only |
| ownerInverse | eq, lt | — | [65] | OPEN; paper width/count only |
| ownerInverses | ownerInverse | i / n | [85, 85] | OPEN; paper width/count only |
| nonplan | eq, ownerRows, branchLoop, paths, ownerInverses | — | [496, 519, 120] | OPEN; paper width/count only |
| forestRow | eq, lt, le | — | [36] | OPEN; paper width/count only |
| forestRows | forestRow | i / n | [52, 52] | OPEN; paper width/count only |
| parent | eq | — | [33] | OPEN; paper width/count only |
| forestLink | eq, lt, parent | — | [88] | OPEN; paper width/count only |
| forestLinks | forestLink | i / n | [104, 104] | OPEN; paper width/count only |
| dartMeta | eq, lt | — | [87] | OPEN; paper width/count only |
| edgeDarts | eq, dartMeta | i / m | [232, 232] | OPEN; paper width/count only |
| rotationPositions | lt, eq | i / len | [43, 43] | OPEN; paper width/count only |
| rotations | natok, rotationPositions | u / n | [75, 118, 43] | OPEN; paper width/count only |
| nextIndex | eq | — | [12] | PASS prior bound evidence, not replayed |
| faceNext | nextIndex | — | [33] | OPEN; paper width/count only |
| facePositions | lt, eq, faceNext, nextIndex | i / len | [103, 103] | OPEN; paper width/count only |
| faces | lt, facePositions | h / nh | [135, 238, 103] | OPEN; paper width/count only |
| countV | eq | i / n | [24, 24] | PASS exact typed, this card |
| countE | eq | i / m | [29, 29] | PASS exact typed, this card |
| countF | eq | i / nh | [34, 34] | PASS exact typed, this card |
| eulerRoot | countV, countE, countF, eq | — | [130, 87] | PASS exact typed conditional on in-range getters, this card |
| euler | eq, eulerRoot | i / n | [164, 251, 87] | BEGUN; frozen conditional draft, NOT RUN |
| plan | eq, natok, le, forestRows, forestLinks, edgeDarts, rotations, faces, euler | — | [870, 995, 233] | OPEN; paper width/count only |
| check | eq, natok, le, edgesValid, nonplan, plan | — | [976, 1037, 233] | OPEN; paper width/count only |
