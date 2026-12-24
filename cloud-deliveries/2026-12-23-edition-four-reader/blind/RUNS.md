# Ten runs

Each run was one start of a compiled program for the observer `ordinary`. `document-*.json` is the input, `expected-*.jsonl` the expected record that was frozen beforehand (empty if the page refuses the document). The program that ran document-C can have at most 2 calls open.

| Run | Document | Exit | Standard output | Standard error |
|---|---|---|---|---|
| 1 | document-A.json | no exit code: the operating system ended it (signal 11) | run-1.stdout, 4166 bytes | empty |
| 2 | document-A.json | 3 | run-2.stdout, 3966 bytes | `no room` |
| 3 | document-A.json | 2 | run-3.stdout, 0 bytes | empty |
| 4 | document-R.json | 2 | run-4.stdout, 0 bytes | `out of memory` |
| 5 | document-A.json | 3 | run-5.stdout, 8458 bytes | empty |
| 6 | document-C.json | 3 | run-6.stdout, 9792 bytes | empty |
| 7 | document-C.json | 0 | run-7.stdout, 9592 bytes | empty |
| 8 | document-A.json | 1 | run-8.stdout, 10150 bytes | empty |
| 9 | document-A.json | no exit code: the operating system ended it (signal 9) | run-9.stdout, 6252 bytes | empty |
| 10 | document-A.json | 0 | run-10.stdout, 9374 bytes | empty |
