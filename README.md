# Testgen

Writes the tests of a feature from its rows. No model runs in here.

Horus is the rail: it hands out the job and runs the checks. Archimedes is the calculus: it says whether one answer fits, several or none. This repository is the engine: it lists the possible answers and writes the text of the one that fits.

`engine.py JOB.json` is the only way in. Its head says what a job holds and what comes back. Each module in `emit/` writes one kind of text.

Tests: `ARCHIMEDES=.../archimedes.py LEGIS=.../legis/scripts python3 -m unittest discover -s tests`
