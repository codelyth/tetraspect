import subprocess
import sys
import unittest


class TestBackendEntrypoint(unittest.TestCase):
    def test_version_command(self) -> None:
        result = subprocess.run(
            [sys.executable, "-m", "backend.app", "--version"],
            capture_output=True,
            text=True,
            check=True,
        )

        self.assertEqual(result.stdout.strip(), "TetraSpect 0.1.0")


if __name__ == "__main__":
    unittest.main()
