# MELD Annotation Verification

- Verification date: 2026-12-07
- Annotation source: https://github.com/declare-lab/MELD/tree/master/data/MELD
- Reference paper: https://aclanthology.org/P19-1050/

| Split | Reported utterances | Observed utterances | Reported dialogues | Observed dialogues |
| --- | ---: | ---: | ---: | ---: |
| train | 9989 | 9989 | 1039 | 1038 |
| dev | 1109 | 1109 | 114 | 114 |
| test | 2610 | 2610 | 280 | 280 |

The downloaded training CSV contains dialogue IDs from 0 to 1038, with ID 60 absent. No training rows had an empty dialogue ID, and no duplicate training dialogue/utterance ID pairs were found. The reason for the absent ID remains unverified.

Verified training emotion labels: anger, disgust, fear, joy, neutral, sadness, surprise.

Preserve the official split files and original IDs. Use the split together with the dialogue and utterance IDs when matching annotations to media.

## Development Split Media Audit

- Archive: `MELD.Raw/dev.tar.gz` from the official media download.
- Filename audit: 1,109 unique expected clip names and 1,112 unique MP4 names in the archive. Of these, 1,108 matched, one expected clip was missing, and four archive clips had no annotation. No duplicate MP4 basenames were detected.
- Missing clip: `dia110_utt7.mp4`.
- Unmatched archive clips: `dia49_utt4.mp4`, `dia49_utt5.mp4`, `dia66_utt9.mp4`, and `dia66_utt10.mp4`.
- Sample validation: FFprobe identified H.264 video and AAC audio in one matched clip with a duration of 5.004996 seconds. FFmpeg decoded both streams with exit code 0.
- Scope: Filename matching covered the development archive. Full decoding covered one matched clip. Training and test media have yet to be audited.

Build the manifest from annotation rows. Mark the missing clip as `missing_media` and exclude archive clips without annotations from evaluation.

## Manifest Validation

The manifest preserves one row per annotation and checks the expected MP4 path against the corresponding split archive.

| Split | Annotation rows | Present in archive | Missing media |
| --- | ---: | ---: | ---: |
| train | 9989 | 9989 | 0 |
| dev | 1109 | 1108 | 1 |
| test | 2610 | 2610 | 0 |

Archive paths with a leading `./` are normalized. macOS `._` metadata entries are excluded. These counts verify filename matches. Full media decoding was checked on one development clip.

## Development Split Audio Extraction

- Manifest records processed: 1,109
- WAV files produced: 1,108
- Missing media: 1 (`dev_splits_complete/dia110_utt7.mp4`)
- Extraction failures: 0

Audio was exported as 16 kHz, mono, 16-bit PCM WAV. Generated files are stored locally under `data/processed/meld/audio/dev/`.
