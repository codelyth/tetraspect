import io
import tarfile
import unittest
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from backend.app.audio.meld_batch import extract_dev_audio_batch


class TestMeldAudioBatch(unittest.TestCase):
    def test_extracts_selected_clip_and_skips_missing_media(self) -> None:
        present_clip = "dev_splits_complete/dia7_utt0.mp4"
        missing_clip = "dev_splits_complete/dia7_utt1.mp4"
        rows = [
            {"clip_path": present_clip, "media_status": "present_in_archive"},
            {"clip_path": missing_clip, "media_status": "missing_media"},
        ]

        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            archive_path = root / "dev.tar.gz"
            output_dir = root / "audio"
            payload = b"selected clip contents"

            with tarfile.open(archive_path, "w:gz") as archive:
                entry = tarfile.TarInfo(f"./{present_clip}")
                entry.size = len(payload)
                archive.addfile(entry, io.BytesIO(payload))

            def check_extraction(source_path: Path, output_path: Path) -> Path:
                self.assertEqual(source_path.read_bytes(), payload)
                self.assertEqual(output_path, output_dir / "dia7_utt0.wav")
                return output_path

            with patch(
                "backend.app.audio.meld_batch.extract_audio",
                side_effect=check_extraction,
            ) as extraction:
                statuses = extract_dev_audio_batch(archive_path, rows, output_dir)

            extraction.assert_called_once()
            self.assertEqual(
                statuses,
                {present_clip: "extracted", missing_clip: "missing_media"},
            )

    def test_continues_after_one_clip_fails_to_convert(self) -> None:
        failed_clip = "dev_splits_complete/dia7_utt0.mp4"
        valid_clip = "dev_splits_complete/dia7_utt1.mp4"
        rows = [
            {"clip_path": failed_clip, "media_status": "present_in_archive"},
            {"clip_path": valid_clip, "media_status": "present_in_archive"},
        ]

        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            archive_path = root / "dev.tar.gz"
            output_dir = root / "audio"
            payload = b"sample clip"

            with tarfile.open(archive_path, "w:gz") as archive:
                for clip in (failed_clip, valid_clip):
                    entry = tarfile.TarInfo(clip)
                    entry.size = len(payload)
                    archive.addfile(entry, io.BytesIO(payload))

            valid_output = output_dir / "dia7_utt1.wav"
            with patch(
                "backend.app.audio.meld_batch.extract_audio",
                side_effect=[
                    subprocess.CalledProcessError(1, ["ffmpeg"]),
                    valid_output,
                ],
            ) as extraction:
                statuses = extract_dev_audio_batch(archive_path, rows, output_dir)

        self.assertEqual(
            statuses,
            {failed_clip: "extraction_failed", valid_clip: "extracted"},
        )
        self.assertEqual(extraction.call_count, 2)
        self.assertEqual(extraction.call_args.args[1], valid_output)