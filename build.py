#!/usr/bin/env python3
"""Build the kathavan-api release artefact.

Usage (from the repository root):

    python build.py

Output:

    dist/kathavan-api-<version>.tar.gz

The servers unpack this file into /opt/kathavan-api/releases/<version>/ and the
deploy script points /opt/kathavan-api/current at it.
"""
import compileall
import datetime
import getpass
import hashlib
import json
import os
import platform
import shutil
import sys
import tarfile
import uuid
import re
import gzip
import subprocess

ROOT = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(ROOT, "dist")
STAGING = os.path.join(ROOT, "build", "staging")
SKIP_DIRS = {".git", "dist", "build"}
TIDY_EXTENSIONS = {".html", ".css", ".js"}


def read_version():
    with open(os.path.join(ROOT, "VERSION"), encoding="utf-8") as f:
        return f.read().strip()

def read_source_date(version):
    epoch = os.environ.get("SOURCE_DATE_EPOCH")

    if epoch is not None:
        try:
            timestamp = int(epoch)
            return datetime.datetime.fromtimestamp(
                timestamp, datetime.timezone.utc
            ).date().isoformat()
        except (ValueError, OverflowError, OSError):
            raise ValueError("Invalid SOURCE_DATE_EPOCH value")

    with open(os.path.join(ROOT, "CHANGELOG.md"), encoding="utf-8") as f:
        text = f.read()

    match = re.search(
        rf"##\s+{re.escape(version)}\s+-\s+(\d{{4}}-\d{{2}}-\d{{2}})",
        text
    )

    if not match:
        raise ValueError(f"Release date not found for version {version}")

    return match.group(1)


def syntax_check():
    # Fail early if any module has a syntax error.
    ok = compileall.compile_dir(os.path.join(ROOT, "src"), quiet=1)
    if not ok:
        sys.exit("build: syntax errors found, stopping")


def collect_files():
    found = []

    source_dir = os.path.join(ROOT, "src")
    package_dir = os.path.join(source_dir, "kathavan_api")

    for dirpath, dirnames, filenames in os.walk(package_dir):
        dirnames[:] = sorted(
            d for d in dirnames if d != "__pycache__"
        )
        filenames.sort()

        for name in filenames:
            if name.endswith(".pyc"):
                continue

            full_path = os.path.join(dirpath, name)
            rel_path = os.path.relpath(full_path, source_dir)
            rel_path = rel_path.replace("\\", "/")

            found.append(rel_path)

    return sorted(found)

def stage(files):
    if os.path.exists(STAGING):
        shutil.rmtree(STAGING)

    for rel in files:
        src = os.path.join(ROOT, "src", rel)
        dst = os.path.join(STAGING, rel)

        os.makedirs(os.path.dirname(dst), exist_ok=True)

        if os.path.splitext(rel)[1] in TIDY_EXTENSIONS:
            with open(src, encoding="utf-8") as fin, open(
                dst, "w", encoding="utf-8", newline="\n"
            ) as fout:
                for line in fin:
                    fout.write(line.rstrip() + "\n")
        else:
            shutil.copyfile(src, dst)

    shutil.copyfile(os.path.join(ROOT, "VERSION"), os.path.join(STAGING, "VERSION"))


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def write_metadata(version, files):
    info = {
        "name": "kathavan-api",
        "version": version,
       "built_at": read_source_date(version) + "T00:00:00+05:30",
        "build_id": f"kathavan-api-{version}",
        "builder": "reproducible-builder",
        "python": "3",
        "source_root": "kathavan-api",
    }
    with open(os.path.join(STAGING, "BUILD-INFO.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(info, f, indent=2)
    manifest_files = sorted(files) + ["VERSION", "BUILD-INFO.json"]
    manifest = {"files": {rel: sha256_of(os.path.join(STAGING, rel)) for rel in manifest_files}}
    with open(os.path.join(STAGING, "MANIFEST.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, indent=2)


def make_tarball(version, files):
    os.makedirs(DIST, exist_ok=True)
    prefix = f"kathavan-api-{version}"
    out = os.path.join(DIST, prefix + ".tar.gz")

    with open(out, "wb") as raw:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as gz:
            with tarfile.open(fileobj=gz, mode="w", format=tarfile.PAX_FORMAT) as tar:
                for rel in sorted(files) + ["VERSION", "BUILD-INFO.json", "MANIFEST.json"]:
                    source = os.path.join(STAGING, rel)
                    arcname = f"{prefix}/{rel}"

                    info = tar.gettarinfo(source, arcname=arcname)
                    info.uid = 0
                    info.gid = 0
                    info.uname = ""
                    info.gname = ""
                    info.mtime = 0
                    info.mode = 0o644

                    with open(source, "rb") as file:
                        tar.addfile(info, file)

    return out
def write_build_record(archive_path):
    result = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=ROOT,
        capture_output=True,
        text=True
    )

    record = {
        "builder": getpass.getuser(),
        "built_at": datetime.datetime.now().astimezone().isoformat(),
        "python": sys.version,
        "artifact": os.path.basename(archive_path),
        "sha256": sha256_of(archive_path),
        "git_commit": result.stdout.strip() if result.returncode == 0 else "unknown",
    }

    record_path = os.path.join(DIST, "build-record.json")

    with open(record_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(record, f, indent=2)


def main():
    version = read_version()
    syntax_check()
    files = collect_files()
    stage(files)
    write_metadata(version, files)
    out = make_tarball(version, files)
    write_build_record(out)
    print(f"built {os.path.relpath(out, ROOT)}")
    print(f"sha256 {sha256_of(out)}")


if __name__ == "__main__":
    main()
