"""The tests of one scope from its rows: the live enclosure, run to its end.
JOB  store  what slices.py admitted        scope  card:NAME or ROOT        read  for ROOT, the witness file of each feature
One answer: the suite's files, each path as it stands in `out`. `open` names each row with a survivor, for English."""
import json
import tempfile
from pathlib import Path

import mechanical


def step(job, folder, do, **more):
    told = mechanical.perform(dict(do=do, store=job['store'], scope=job['scope'], read=job.get('read'), folder=str(folder),
                                   script=dict(path=mechanical.__file__), **more), folder/'laid')
    if told.get('error'):
        raise RuntimeError(told['error'])
    return Path(told['value'])


def answers(job):
    with tempfile.TemporaryDirectory() as at:
        folder = Path(at)/'job'
        tree = json.loads(step(job, folder, 'cases').read_text())
        left = json.loads((folder/'open.json').read_text())
        files = {}
        if not all(case.get('cut') for case in tree['children']):
            (Path(at)/'record.json').write_text(json.dumps(mechanical.inventory(job['scope'], tree, 'rows')))
            step(job, folder, 'write', cases=str(Path(at)/'record.json'))
            files = {path.name: path.read_text() for path in (folder/'tests').iterdir() if path.is_file()}
    return dict(answers={'suite': files} if files else {}, shows=lambda name: True, does=lambda name: name,
                open=[dict(spot=row['row'], asks=row['sentence'], why=row['why']) for row in left])
