import hashlib
import json
import os
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


class TestReproducibleBuild(unittest.TestCase):

    def test_builds_are_identical_in_different_folders(self):
        hashes = []

        with tempfile.TemporaryDirectory() as temp:
            for folder in ("first", "second"):
                destination = Path(temp) / folder
                destination.mkdir()

                for item in REPO.iterdir():
                    if item.name in {".git", "dist", "build", ".repro-tmp"}:
                        continue
                    if item.is_dir():
                        import shutil
                        shutil.copytree(item, destination / item.name,
                                        ignore=shutil.ignore_patterns("_pycache_", "*.pyc"))
                    else:
                        import shutil
                        shutil.copy2(item, destination / item.name)

                subprocess.run(
                    [sys.executable, "build.py"],
                    cwd=destination,
                    check=True,
                    capture_output=True,
                    text=True
                )

                archive = next((destination / "dist").glob("*.tar.gz"))
                hashes.append(hashlib.sha256(archive.read_bytes()).hexdigest())

        self.assertEqual(hashes[0], hashes[1])

    def test_archive_contains_only_allowed_files(self):
        version = (REPO / "VERSION").read_text(encoding="utf-8").strip()
        archive = REPO / "dist" / f"kathavan-api-{version}.tar.gz"

        self.assertTrue(archive.exists())

        with tarfile.open(archive, "r:gz") as tar:
            names = tar.getnames()
            prefix = f"kathavan-api-{version}/"

            for name in names:
                self.assertTrue(name.startswith(prefix))
                relative = name[len(prefix):]

                self.assertIn(
                    relative.split("/")[0],
                    {"kathavan_api", "VERSION", "BUILD-INFO.json", "MANIFEST.json"}
                )

    def test_manifest_paths_and_hashes(self):
        version = (REPO / "VERSION").read_text(encoding="utf-8").strip()
        archive = REPO / "dist" / f"kathavan-api-{version}.tar.gz"

        with tarfile.open(archive, "r:gz") as tar:
            prefix = f"kathavan-api-{version}/"
            manifest_file = tar.extractfile(prefix + "MANIFEST.json")
            manifest = json.load(manifest_file)

            for path, expected_hash in manifest["files"].items():
                self.assertNotIn("\\", path)

                content = tar.extractfile(prefix + path).read()
                actual_hash = hashlib.sha256(content).hexdigest()

                self.assertEqual(actual_hash, expected_hash)


if __name__ == "__main__":
    unittest.main()