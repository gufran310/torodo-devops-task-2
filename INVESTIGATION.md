# Investigation of Release 2.14.0

## 1. Objective

The objective of this investigation is to identify why two release artefacts for version 2.14.0 have different SHA-256 hashes and determine which upload matches the files deployed on production.

## 2. Upload Identification

Two artefacts with the same filename were found:

| Detail | Upload 1 | Upload 2 |
|---|---|---|
| SHA-256 | a24028e9b1588e15362e6880b4878a250357be8dc64ea23181ac9b547e326735 | 607c90e4d0dad15c25f5fe59b4458882531de9507f266d3e0b1896a15089848f |
| Uploaded by | Lipsa (developer) | CI bot |
| Time | 18:44 | 18:51 |
| Build environment | Windows laptop | Linux CI runner |

The release thread confirms that Upload 1 was uploaded by Lipsa for staging and Upload 2 was uploaded by the CI bot.

## 3. Evidence Collected

### Evidence 1: Artifact inspection

Command used:

python tools/inspect_artifact.py ..\evidence\upload-1\kathavan-api-2.14.0.tar.gz

The inspection showed that Upload 1 contains:

- config/local-overrides.json
- tests/test_app.py
- Python __pycache__ files
- build.py and other development files
- BUILD-INFO metadata containing Lipsa's laptop details.

Upload 1 also contains a different build ID, build time, Python version and source path.

### Evidence 2: Production checksum comparison

Command used:

python tools/inspect_artifact.py ..\evidence\upload-1\kathavan-api-2.14.0.tar.gz --against ..\evidence\prod-api-01_release-2.14.0.sha256

Result:

RESULT: NO MATCH

The comparison found 28 different file hashes, two files present only in the artefact, and one file present only on the server.

The two extra artefact files were:

- config/local-overrides.json
- tests/__pycache__/test_app.cpython-310.pyc

### Evidence 3: Upload 2 production comparison

Command used:

python tools/inspect_artifact.py ..\evidence\upload-2\kathavan-api-2.14.0.tar.gz --against ..\evidence\prod-api-01_release-2.14.0.sha256

Result:

RESULT: NO MATCH

However, all 31 files inside Upload 2 matched the production server hashes. The only additional file on the server was .deployed, which is a deployment marker and is not part of the release archive.

Therefore, Upload 2 is the artefact whose contents match production.

### Evidence 4: Upload-to-upload comparison

Command used:

python tools/inspect_artifact.py ..\evidence\upload-1\kathavan-api-2.14.0.tar.gz --diff ..\evidence\upload-2\kathavan-api-2.14.0.tar.gz

Result:

RESULT: DIFFERENT

The comparison identified differences in archive metadata, file contents, file ordering, timestamps, ownership and permissions.

## 4. Differences Found Between Upload 1 and Upload 2

The investigation identified these differences:

1. Gzip header timestamps were different.
2. Upload 1 contained extra files, including config/local-overrides.json.
3. Upload 1 contained an extra test cache file.
4. Archive member order was different.
5. File permissions (mode) were different.
6. User IDs (UID) were different.
7. Group IDs (GID) were different.
8. User names (uname) were different.
9. Group names (gname) were different.
10. File modification timestamps were different, including fractional timestamps in PAX records.
11. File sizes were different in 22 of 31 common members.
12. File contents differed in 28 of 31 common members.

Content differences included:

- CRLF line endings in Upload 1 compared with LF line endings in Upload 2.
- Different BUILD-INFO.json values, including build ID, builder, build time, Python version and source path.
- Different MANIFEST.json file hashes.

## 5. Why Staging Reported debug: true

Upload 1 included:

config/local-overrides.json

Its contents included:

json
{
  "debug": true,
  "page_size": 5,
  "cdn_base": "http://127.0.0.1:9000/audio",
  "note": "Local development only. Turns on debug mode. Must never be shipped."
}


The application's src/kathavan_api/config.py contains the default setting:

"debug": False

The same file has a _find_local_overrides() function that searches for the local override file. Its load_settings() function reads that file and applies its values using settings.update(...).

As a result, the debug: true value from the extra local override file can replace the default debug: false setting.

This explains the staging debug setting and shows why local development configuration must not be included in a production release.

## 6. File Present Only on Production Server

The production comparison identified:

.deployed

This file exists on the production server but not inside Upload 2.

It is a deployment marker created on the server. It is not part of the release artefact, so its presence does not mean the application files are different.

All 31 files in Upload 2 match the corresponding production file hashes.

## 7. Root Cause

The original release process was not reproducible.

Different machines produced different archive contents because of:

- Machine-specific build metadata.
- Current build timestamps.
- Different file line endings.
- Different file permissions and ownership.
- Unsorted archive file order.
- Extra local configuration and development files.
- Python cache files.
- Different archive metadata.

Therefore, two builds from the same source could produce different SHA-256 hashes.

## 8. Conclusion

The evidence confirms that Upload 1 was the developer's laptop build used for staging, while Upload 2 was the CI build whose 31 archive files match production.

The config/local-overrides.json file in Upload 1 explains the staging debug configuration.

The build process must be corrected to include only approved release files and generate deterministic metadata, file ordering, permissions, timestamps and line endings.

The goal for version 2.15.0 is to produce exactly identical release artefacts on Windows and Linux.