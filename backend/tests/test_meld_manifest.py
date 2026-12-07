import io
import tarfile
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from backend.app.data.meld_manifest import build_dev_manifest, build_manifest

class TestMeldManifest(unittest.TestCase):
    def test_build_dev_manifest_preserves_annotation_rows(self) -> None:
        with TemporaryDirectory() as temp_dir:
            meld_dir = Path(temp_dir)
            (meld_dir / "dev_sent_emo.csv").write_text(
                "Dialogue_ID,Utterance_ID,Emotion\n"
                "7,0,joy\n"
                "7,1,sadness\n",
                encoding="utf-8-sig",
            )

            archive_dir = meld_dir / "MELD.Raw"
            archive_dir.mkdir()
            with tarfile.open(archive_dir / "dev.tar.gz", "w:gz") as archive:
                payload = b"placeholder"
                for name in ("dia7_utt0.mp4", "dia99_utt0.mp4"):
                    entry = tarfile.TarInfo(f"dev_splits_complete/{name}")
                    entry.size = len(payload)
                    archive.addfile(entry, io.BytesIO(payload))

            rows = build_dev_manifest(meld_dir)

        self.assertEqual(len(rows), 2)
        self.assertEqual(
            [
                (row["split"], row["clip_path"], row["emotion"], row["media_status"])
                for row in rows
            ],
            [
                ("dev", "dev_splits_complete/dia7_utt0.mp4", "joy", "present_in_archive"),
                ("dev", "dev_splits_complete/dia7_utt1.mp4", "sadness", "missing_media"),
            ],
        )

    def test_test_split_normalizes_paths_and_ignores_metadata(self) -> None:
        with TemporaryDirectory() as temp_dir:
            meld_dir = Path(temp_dir)
            (meld_dir / "test_sent_emo.csv").write_text(
                "Dialogue_ID,Utterance_ID,Emotion\n"
                "7,0,joy\n"
                "7,1,sadness\n",
                encoding="utf-8-sig",
            )

            archive_dir = meld_dir / "MELD.Raw"
            archive_dir.mkdir()
            with tarfile.open(archive_dir / "test.tar.gz", "w:gz") as archive:
                payload = b"placeholder"
                for name in ("dia7_utt0.mp4", "._dia7_utt1.mp4"):
                    entry = tarfile.TarInfo(f"./output_repeated_splits_test/{name}")
                    entry.size = len(payload)
                    archive.addfile(entry, io.BytesIO(payload))

            rows = build_manifest(meld_dir, "test")

        self.assertEqual(
            [(row["clip_path"], row["media_status"]) for row in rows],
            [
                ("output_repeated_splits_test/dia7_utt0.mp4", "present_in_archive"),
                ("output_repeated_splits_test/dia7_utt1.mp4", "missing_media"),
            ],
        )