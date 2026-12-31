## Reproducible Build

The release build is reproducible across Linux and Windows.

### Release: 2.15.0

*SHA-256:*

9f04b252b854a7c7ad3ba2cb8d4617c181ba9a60abef04bc45804d7a5220676d

### Build Verification

- [Successful Linux and Windows workflow](https://github.com/gufran310/torodo-devops-task-2/actions/runs/52906556234)
- [Earlier failed workflow](https://github.com/gufran310/torodo-devops-task-2/actions/runs/52881541228/job/163724488533)
### Verification Commands

```powershell
python build.py
python -m unittest discover -s tests -v
python tools/verify_repro.py
python tools/hash_dist.py
python tools/inspect_artifact.py dist/kathavan-api-2.15.0.tar.gz

### Artifact Inspection Result

file: kathavan-api-2.15.0.tar.gz
size: 8446 bytes
sha256: 9f04b252b854a7c7ad3ba2cb8d4617c181ba9a60abef04bc45804d7a5220676d
gzip mtime: 0
members: 20
mode: 644
uid/gid: 0/0```
