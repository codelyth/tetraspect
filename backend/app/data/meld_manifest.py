import csv
import tarfile
from pathlib import Path, PurePosixPath


CLIP_DIRECTORIES = {
    "train": "train_splits",
    "dev": "dev_splits_complete",
    "test": "output_repeated_splits_test",
}


def build_manifest(meld_dir: Path, split: str) -> list[dict[str, str]]:
    if split not in CLIP_DIRECTORIES:
        raise ValueError(f"Unsupported MELD split: {split}")

    clip_directory = CLIP_DIRECTORIES[split]
    csv_path = meld_dir / f"{split}_sent_emo.csv"
    archive_path = meld_dir / "MELD.Raw" / f"{split}.tar.gz"

    media_entries: set[str] = set()
    with tarfile.open(archive_path, mode="r|gz") as archive:
        for entry in archive:
            path = PurePosixPath(entry.name)
            if entry.isfile() and path.suffix == ".mp4" and not path.name.startswith("._"):
                media_entries.add(path.as_posix())

    manifest = []
    with csv_path.open(encoding="utf-8-sig", newline="") as annotations:
        for row in csv.DictReader(annotations):
            dialogue_id = row["Dialogue_ID"]
            utterance_id = row["Utterance_ID"]
            clip_path = f"{clip_directory}/dia{dialogue_id}_utt{utterance_id}.mp4"

            manifest.append({
                "split": split,
                "dialogue_id": dialogue_id,
                "utterance_id": utterance_id,
                "emotion": row["Emotion"],
                "clip_path": clip_path,
                "media_status": (
                    "present_in_archive" if clip_path in media_entries else "missing_media"
                ),
            })

    return manifest


def build_dev_manifest(meld_dir: Path) -> list[dict[str, str]]:
    return build_manifest(meld_dir, "dev")