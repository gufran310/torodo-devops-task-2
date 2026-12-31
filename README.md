## Reproducible Build

The release build is reproducible across Linux and Windows.

### Release: 2.15.0

*SHA-256:*

text
6bfab8af2556970b611967b774084e99f96a393ed8009309bbe5fb1b534d901e


### Build Verification

- [Successful Linux and Windows workflow](https://github.com/gufran310/torodo-devops-task-2/actions/runs/52906556234)
- [Earlier failed workflow (before fixes)](https://github.com/gufran310/torodo-devops-task-2/actions/runs/52881541228/job/163724488533)

### Verification Commands

powershell
python build.py
python -m unittest discover -s tests -v
python tools/verify_repro.py
python tools/hash_dist.py
python tools/inspect_artifact.py dist/kathavan-api-2.15.0.tar.gz


The reproducibility verification reports:

text
RESULT: IDENTICAL


Linux and Windows builds produce identical release artefacts.