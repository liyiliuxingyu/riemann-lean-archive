"""Exercise evidence checks on temporary views of a real, successful batch."""
from contextlib import contextmanager
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from check_archived_batch import check_archive

HERE = Path(__file__).resolve().parent
MANIFEST = HERE / "batch-0002.json"
EVIDENCE = HERE / "evidence-0002"


@contextmanager
def temporary_evidence():
    with TemporaryDirectory() as path:
        folder = Path(path)
        for src in EVIDENCE.iterdir():
            if src.name in {"archive.json", "job-events.log", "receipt.json"}:
                (folder / src.name).write_bytes(src.read_bytes())
            elif src.is_file():
                (folder / src.name).symlink_to(src)
        yield folder


class EvidenceTest(unittest.TestCase):
    def test_missing_upload(self):
        with temporary_evidence() as folder:
            for name in ("archive.json", "job-events.log"):
                (folder / name).unlink()
            with self.assertRaisesRegex(ValueError, "missing upload"):
                check_archive(MANIFEST, folder)

    def test_command(self):
        for suffix in ("-compile", "-map", "-stage", "-unstage", "-cold-negative", "-cold-restore"):
            with self.subTest(suffix=suffix), temporary_evidence() as folder:
                path = folder / "receipt.json"
                receipt = json.loads(path.read_bytes())
                cmd = next(c for c in receipt["commands"] if c["step"].endswith(suffix))
                cmd["argv"][0] = "--version"
                path.write_text(json.dumps(receipt))
                with self.assertRaisesRegex(ValueError, "arguments"):
                    check_archive(MANIFEST, folder)

    def test_changed_upload(self):
        cases = [
            (["job-events.log"], "GRH_BATCH: 0002", "GRH_BATCH: 0003", "hosted job batch"),
            (["archive.json", "job-events.log"], "original-pr1-batch-0002", "original-pr1-batch-0003", "upload provenance"),
        ]
        for names, original, changed, failure in cases:
            with self.subTest(field=original), temporary_evidence() as folder:
                for name in names:
                    path = folder / name
                    text = path.read_text()
                    self.assertIn(original, text)
                    path.write_text(text.replace(original, changed))
                with self.assertRaisesRegex(ValueError, failure):
                    check_archive(MANIFEST, folder)

    def test_wrong_count(self):
        with temporary_evidence() as folder:
            path = folder / "archive.json"
            record = json.loads(path.read_bytes())
            record["checkpoint_members"] -= 1
            path.write_text(json.dumps(record))
            with self.assertRaisesRegex(ValueError, "archive member counts"):
                check_archive(MANIFEST, folder)


if __name__ == "__main__":
    unittest.main()
