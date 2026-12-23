"""Runs the reference evaluator (built from reference/ocaml, see its README) and gives its record."""
import json
import subprocess


def record(evaluator, document, observer):
    """(exit status, the record's bytes, the message). A tool error has status 2 and no record."""
    start = json.loads(document)
    run = subprocess.run([evaluator, '%s/%s' % (start['batch'], start['start']), observer, 'program-stdin', str(len(document))], input=document, capture_output=True, check=False)
    return run.returncode, run.stdout, run.stderr.decode('utf-8', 'replace').strip()


def ending(status, output):
    """How a run ended, in a word or two."""
    if status:
        return 'tool error' if status == 2 else 'crash %d' % status
    last = json.loads(output.splitlines()[-1])
    if last['kind'] == 'pre-entry':
        return 'refused before entry'
    projection = last['projection']
    if 'stop' in projection:
        return 'stop: ' + projection['stop'].get('axis', 'interruption')
    return 'failure' if 'failure' in projection else 'result'
