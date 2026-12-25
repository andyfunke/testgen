#!/usr/bin/env python3
"""The one way Horus calls an engine. No model.

usage: engine.py JOB.json        prints one line of JSON

Horus is the rail: it writes the job and runs the checks afterwards. Archimedes is the calculus: it says whether one
answer fits, several or none. The engine is the emitter: it lists the answers and writes the text of the one that fits.

JOB  emit   a module in emit/ of this repository
     node   the feature
     out    the folder this job may write in
     pick   only on a second call: the name of the answer the model chose among the rivals
     ...    whatever the module asks for, such as the rows or the compiler's report

A module in emit/ has answers(job), which returns a dict:
     answers  {name: {path in out: text}}
     shows    name -> True when the answer agrees with everything the rows or the report show
     does     name -> what the answer does, as an immutable value
     open     spots no row fills, each {'spot', 'asks'}; the answers leave them out

Printed: state  written  one answer fitted, or the pick; `files` has the hash of each
                choose   several fit; `rivals` has each one's name and files, and nothing is written
                none     nothing fits: a question about the spec, and nothing is written
                failed   the module stopped; `why` says how
         open   the spots left for the model
The exit code is 0 for every state but `failed`."""
import hashlib
import importlib
import json
import os
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True


def place(name):
    """A sibling: ARCHIMEDES (archimedes.py) or LEGIS (its scripts folder) from the environment, else in the package."""
    if os.environ.get(name):
        return Path(os.environ[name]).resolve()
    for path in {'ARCHIMEDES': ('archimedes/archimedes.py', 'archimedes/scripts/archimedes.py'),
                 'LEGIS': ('legis/scripts', 'legis/skills/legis/scripts')}[name]:
        for up in HERE.parents[:3]:
            if (up / path).exists():
                return up / path
    raise FileNotFoundError(f'{name} is not set and stands nowhere beside {HERE}')


def lay(files, out):
    """Writes the files whole or not at all, and only inside out. -> {path: sha256}"""
    out = Path(out).resolve()
    for path in files:
        if not (out / path).resolve().is_relative_to(out) or Path(path).is_absolute():
            raise ValueError(f'{path} is outside {out}')
    for path, text in files.items():
        target = out / path
        target.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile('w', dir=target.parent, delete=False, encoding='utf8') as new:
            new.write(text)
        os.replace(new.name, target)
    return {path: hashlib.sha256(text.encode()).hexdigest() for path, text in sorted(files.items())}


def run(job):
    sys.path[:0] = [str(HERE), str(place('ARCHIMEDES').parent)]
    import archimedes
    made = importlib.import_module('emit.' + job['emit']).answers(job)
    answers, told = made['answers'], dict(node=job['node'], emit=job['emit'], open=made.get('open', []))
    state, groups = archimedes.fit(answers, made['shows'], made['does'])
    if 'pick' in job:
        if state == 'none' or job['pick'] not in {name for g in groups for name in g}:
            raise ValueError(f"{job['pick']!r} is not among the answers that fit")
        return dict(told, state='written', answer=job['pick'], files=lay(answers[job['pick']], job['out']))
    if state == 'one':
        return dict(told, state='written', answer=groups[0][0], files=lay(answers[groups[0][0]], job['out']))
    if state == 'several':
        return dict(told, state='choose', rivals=[dict(name=g[0], same=list(g[1:]), files=answers[g[0]]) for g in groups])
    return dict(told, state='none', tried=len(answers))


def main():
    try:
        job = json.loads(Path(sys.argv[1]).read_text())
        told = run(job)
    except Exception as error:
        told = dict(state='failed', why=f'{type(error).__name__}: {error}')
    print(json.dumps(told, sort_keys=True, ensure_ascii=False))
    sys.exit(told['state'] == 'failed')


if __name__ == '__main__':
    main()
