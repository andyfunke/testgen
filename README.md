# Testgen

Writes the tests of a feature from its rows. No model runs in here.

Horus is the rail: it hands out the job and runs the checks. Archimedes is the calculus: it says whether one answer fits, several or none. This repository is the engine: it lists the possible answers and writes the text of the one that fits.

`engine.py JOB.json` is the only way in. Its head says what a job holds and what comes back. Each module in `emit/` writes one kind of text.

| File | What it does |
|---|---|
| `emit/tests.py` | a scope's whole suite in one job, for a caller that freezes nothing in between |
| `mechanical.py` | the same work step by step, as Horus calls it: `perform(frame, tests, paths, active, stop)` with `do` = `cases`, `write`, `closes` or `built` |
| `enclosure.py` | the sieve: every wrong version of the rows, struck off by runs on idle processors until none is open |
| `built.py` | a built feature beside its rows: a call it answers otherwise, code no test holds, what no row names |

Legis reads the rows and makes the wrong versions (`declarants.py`, `versions.py`).

Tests: `ARCHIMEDES=.../archimedes.py LEGIS=.../legis/scripts SUPERGIT=.../supergit/hashing.py python3 -m unittest discover -s tests`

`ARCHIMEDES` comes from [Archimedes](https://github.com/andyfunke/archimedes), `LEGIS` from [Legis](https://github.com/andyfunke/legis) (`skills/legis/scripts`) and `SUPERGIT` from [Supergit](https://github.com/andyfunke/supergit) (`skills/supergit/scripts/supergit/hashing.py`). The engine needs newer versions than those published so far: an `archimedes.py` with `fit` (after `f93c200`), a Legis with `declarants.py` and `versions.py` (after `606fa97`), and a `hashing.py` with `Names` (after `dc2b183`). With the published ones most tests fail.
