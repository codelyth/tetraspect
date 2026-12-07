import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory


def extract_audio(source_path: Path, output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with TemporaryDirectory(dir=output_path.parent) as temp_dir:
        temp_path = Path(temp_dir) / "audio.wav"
        subprocess.run(
            [
                "ffmpeg", "-hide_banner", "-loglevel", "error", "-xerror",
                "-i", str(source_path),
                "-map", "0:a:0",
                "-ac", "1",
                "-ar", "16000",
                "-c:a", "pcm_s16le",
                str(temp_path),
            ],
            check=True,
        )
        temp_path.replace(output_path)

    return output_path