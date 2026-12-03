import os
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

from artifact_cleaner import find_artifacts, main


class ArtifactCleanerTests(unittest.TestCase):
    def test_finds_only_old_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            old = root / "old.zip"
            new = root / "new.zip"
            old.write_text("old")
            new.write_text("new")
            old_time = time.time() - 3 * 86400
            os.utime(old, (old_time, old_time))

            artifacts = find_artifacts(root, 2)

            self.assertEqual([item.path for item in artifacts], [str(old)])

    def test_delete_requires_confirmation(self):
        with tempfile.TemporaryDirectory() as directory:
            with mock.patch("sys.argv", ["artifact-cleaner", directory, "--delete"]):
                with self.assertRaises(SystemExit):
                    main()

    def test_pattern_filters_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            old_zip = root / "old.zip"
            old_log = root / "old.log"
            old_zip.write_text("zip")
            old_log.write_text("log")
            old_time = time.time() - 3 * 86400
            os.utime(old_zip, (old_time, old_time))
            os.utime(old_log, (old_time, old_time))

            artifacts = find_artifacts(root, 2, "*.zip")

            self.assertEqual([item.path for item in artifacts], [str(old_zip)])


if __name__ == "__main__":
    unittest.main()
