import shutil
import tarfile
import subprocess
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory

from backend.app.audio.extraction import extract_audio


def extract_dev_audio_batch(
    archive_path: Path,
    rows: list[dict[str, str]],
    output_dir: Path,
) -> dict[str, str]:
    statuses = {row["clip_path"]: "missing_media" for row in rows}
    pending = {
        row["clip_path"]
        for row in rows
        if row["media_status"] == "present_in_archive"
    }

    if not pending:
        return statuses

    with TemporaryDirectory() as temp_dir:
        source_path = Path(temp_dir) / "clip.mp4"

        with tarfile.open(archive_path, mode="r|gz") as archive:
            for entry in archive:
                clip_path = PurePosixPath(entry.name)
                clip_key = clip_path.as_posix()
                if not entry.isfile() or clip_key not in pending:
                    continue

                source = archive.extractfile(entry)
                if source is None:
                    raise OSError(f"Could not read archive member: {clip_key}")

                with source, source_path.open("wb") as target:
                    shutil.copyfileobj(source, target)

                try:
                    extract_audio(source_path, output_dir / f"{clip_path.stem}.wav")
                except subprocess.CalledProcessError:
                    statuses[clip_key] = "extraction_failed"
                else:
                    statuses[clip_key] = "extracted"

                pending.remove(clip_key)

                if not pending:
                    break

    return statuses