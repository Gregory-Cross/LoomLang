# Commands
Reproduction with the reviewed evaluator source and the workshop prefix on PATH:
```sh
time python3 linux-quickstart.py source build-last build
time python3 linux-quickstart.py source build-last one
time python3 linux-quickstart.py source build-last suites
python3 linux-quickstart.py source build-last build       # refuses existing build
python3 linux-quickstart.py source source/no build         # refuses inside source
python3 linux-quickstart.py source not-built one            # refuses absent build
```
The author held the native lock across these sequential commands. The source snapshot was reconstructed byte-for-byte from the public base and the bound prior manifest, rather than installing from the public clone anew. Logs preserve stdout/stderr and shell timings except that the scratch directory and interpreter library prefixes in command/exception text are replaced with <trial>, <delivery> and <python-lib>. No result/digest byte was changed.
