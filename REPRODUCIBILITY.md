# Reproducibility Report

## 1. Introduction

The purpose of this document is to record the sources of differences found during the original release build and explain how they were fixed to make version 2.15.0 reproducible across Windows and Linux.

## 2. Sources of Differences and Fixes

| No. | Source of Difference | Evidence | Fix Applied |
|---|---|---|---|
| 1 | Gzip header timestamp | Upload comparison showed different gzip timestamps. | Set gzip mtime to 0. |
| 2 | File modification timestamps | Archive members had different timestamps. | Set tar member mtime to 0. |
| 3 | File permissions | Uploads had different file modes. | Set archive mode to 644. |
| 4 | User and group ownership | UID and GID differed. | Set UID and GID to 0. |
| 5 | User and group names | uname and gname differed. | Set uname and gname to empty strings. |
| 6 | Archive member ordering | Upload comparison reported different member order. | Sort files before archiving. |
| 7 | Windows and Linux line endings | CRLF and LF differences appeared in text files. | Added .gitattributes with LF rules. |
| 8 | Build-specific metadata | BUILD-INFO.json contained different build IDs, times and machine details. | Use fixed metadata derived from source information. |
| 9 | Manifest differences | MANIFEST.json contained different file hashes. | Generate the manifest from staged release files. |
| 10 | Extra local configuration | Upload 1 contained config/local-overrides.json. | Exclude local configuration from the release archive. |
| 11 | Python cache files | Uploads contained __pycache__ and .pyc files. | Exclude Python cache files from release contents. |
| 12 | Development and test files | Uploads included development-related files. | Package only approved application files. |

## 3. Reproducibility Verification

The build was tested in two different temporary directories with different environment settings.

The verification command was:

python tools/verify_repro.py

The final output is recorded in repro-after.txt.

Result:

RESULT: IDENTICAL

Both builds produced the same SHA-256:

d02853bcabee549db1c69eb12b66ded745d8173f9d0383a0f8a223c8a670a8dc

## 4. Cross-Platform Verification

The GitHub Actions workflow builds the release on:

- Ubuntu Linux
- Windows

Both builds are compared using their SHA-256 hashes.

The latest workflow completed successfully, with all three jobs green:

- Build Ubuntu
- Build Windows
- Compare Linux and Windows hashes

## 5. Rebuild and Verification Commands

Run these commands from the repository root:

powershell
python build.py
python -m unittest discover -s tests -v
python tools/verify_repro.py
python tools/hash_dist.py


## 6. Conclusion

The release build process was improved to remove machine-specific differences and produce consistent archive contents.

The final verification returned RESULT: IDENTICAL, and the GitHub Actions workflow successfully verified the Linux and Windows builds.

This demonstrates that the version 2.15.0 release artefact can be reproduced consistently across the tested environments.