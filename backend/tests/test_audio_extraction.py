import unittest
import wave
from pathlib import Path
from tempfile import TemporaryDirectory

from backend.app.audio.extraction import extract_audio


class TestAudioExtraction(unittest.TestCase):
    def test_converts_stereo_audio_to_mono_pcm_at_16_khz(self) -> None:
        with TemporaryDirectory() as temp_dir:
            source_path = Path(temp_dir) / "stereo.wav"
            output_path = Path(temp_dir) / "processed" / "mono.wav"

            with wave.open(str(source_path), "wb") as source:
                source.setnchannels(2)
                source.setsampwidth(2)
                source.setframerate(8000)
                source.writeframes(b"\x00" * (8000 * 2 * 2))

            self.assertEqual(extract_audio(source_path, output_path), output_path)

            with wave.open(str(output_path), "rb") as audio:
                self.assertEqual(audio.getnchannels(), 1)
                self.assertEqual(audio.getframerate(), 16000)
                self.assertEqual(audio.getsampwidth(), 2)
                self.assertEqual(audio.getnframes(), 16000)