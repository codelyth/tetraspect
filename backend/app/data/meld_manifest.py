import csv
import tarfile
import argparse
import json
from tempfile import NamedTemporaryFile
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

def main() -> None:
    parser = argparse.ArgumentParser(description="Export a MELD split manifest.")
    parser.add_argument("split", choices=CLIP_DIRECTORIES)
    parser.add_argument("--meld-dir", type=Path, default=Path("data/raw/meld"))
    parser.add_argument("--output-dir", type=Path, default=Path("data/processed/meld"))
    args = parser.parse_args()

    rows = build_manifest(args.meld_dir, args.split)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    output_path = args.output_dir / f"{args.split}_manifest.jsonl"

    temp_path = None
    try:
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="\n",
            dir=args.output_dir, delete=False,
        ) as temp_file:
            temp_path = Path(temp_file.name)
            for row in rows:
                temp_file.write(json.dumps(row) + "\n")

        temp_path.replace(output_path)
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)

    print(f"Exported {len(rows)} rows to {output_path}")


if __name__ == "__main__":
    main()