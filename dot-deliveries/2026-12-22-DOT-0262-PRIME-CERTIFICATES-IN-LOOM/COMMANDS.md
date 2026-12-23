# Reproduction and evidence provenance

Commands used in the cloud scratch only, on the exact public 15 inputs from the supplied pin. INPUT_BINDINGS.json copies the path/hash binding supplied by the coordinator. No branch write or external message was made by this private worker. Parent coordinates publication/sealed owner-record receipt. No tool installation or native build.

Expected layout: scratch/inputs/<public repo path>, scratch/public-inputs.json (copy INPUT_BINDINGS.json), scratch/delivery/(this packet). Acquire existing shared check slot, and bound the check process to 1 GiB in the authorised scratch environment. Commands are examples to replay in a new scratch. Do not overwrite the sealed delivery.

```sh
cd scratch/delivery
flock <shared-check-slot> bash -c 'ulimit -v 1048576; python -B build.py'
sha256sum -c PRE-RUN.sha256
flock <shared-check-slot> bash -c 'ulimit -v 1048576; python -B model.py' > LOG.txt 2>&1
flock <shared-check-slot> bash -c 'ulimit -v 1048576; python -B price_bound.py' > PRICE.txt
```

The build step rehashes all 15 inputs before constructing graphs, reports 13 definitions and 631/497 sites. The graph/model source hashes and freeze are PRE-RUN.sha256. The model generated RUNS.json; output chunks are exact ordered portions, each a JSON array written compactly, one LF:

```python
import hashlib,json,pathlib
p=pathlib.Path('.')
i=json.loads((p/'RUNS-INDEX.json').read_bytes())
rows=[]
for f in i['order']:
    b=(p/f['path']).read_bytes()
    assert len(b)==f['bytes']
    assert hashlib.sha256(b).hexdigest()==f['sha256']
    chunk=json.loads(b)
    assert len(chunk)==f['count']
    rows.extend(chunk)
raw=(json.dumps(rows,separators=(',',':'))+'\n').encode('utf-8')
assert len(rows)==i['count']
assert len(raw)==i['original_bytes']
assert hashlib.sha256(raw).hexdigest()==i['original_sha256']
```

For an independent rerun, compare the newly generated RUNS.json bytes to that raw, START-3.json bytes, and comparable RESULTS.json. Python implementation/cache detail may differ by version; public mathematical predictions and logical sums should not. LOG.txt states actual Python version; PRICE.txt is the symbolic formula evaluation. Original RUNS.json was 404,294 bytes; four chunks preserve exactly the original 367 rows and checksum. Do not treat JSON model results as native evaluator output. See REPORT.md for the specific gaps.
