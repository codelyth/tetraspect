# TetraSpect — Development Plan

**Status:** Initial design / proposed implementation, 7 December 2026

**Slogan:** Four Components. One Perspective.

**TR title:** Kaliteye Duyarlı Adaptif Multimodal Füzyon ile Gerçek Zamanlı Çok Konuşmacılı Duygu Analiz Sistemi

**EN title:** Real-Time Multi-Speaker Emotion Recognition System Using Quality-Aware Adaptive Multimodal Fusion

**Repository:** `codelyth/tetraspect` (public)

**Description:** TetraSpect — Real-Time Multi-Speaker Emotion Recognition System Using Quality-Aware Adaptive Multimodal Fusion.

## 1. Purpose and scope
Independent graduation project, not a continuation or copy of HRAI. Predict categorical emotion labels per speaker/utterance from audio, video and text. Develop and evaluate a trainable quality-aware fusion mechanism that adapts to corrupted and missing inputs. Predictions are estimates of expressed emotion, not proof of internal states, deception or mental health. Prioritize graduation deliverables; defer publication-level literature review, but retain focused verified references and the literature section required by the graduation report.

### Requirements
| ID | Requirement | Priority |
|---|---|---|
| FR01 | Offline media input and utterance-level inference | P0 |
| FR02 | Audio, visual and text encoders with common seven-class label mapping | P0 |
| FR03 | Physical quality features and separate predictive uncertainty features | P0 |
| FR04 | Trainable adaptive fusion with explicit missing-modality mask | P0 |
| FR05 | Unimodal, equal-weight and quality-blind learned baselines | P0 |
| FR06 | Clean, corrupted and missing-modality evaluation | P0 |
| FR07 | Speaker-attributed output, probabilities and modality weights | P0 |
| FR08 | Camera/microphone live prototype, ASR and diarization | P0, after offline core |
| FR09 | Active speaker/face association with unknown fallback | P0 for speaker-specific visual claims; advanced tracking P1 |
| FR10 | Results visualization and latency measurement | P0 |
| FR11 | History/export, temporal smoothing and advanced tracking | P1 |
| FR12 | Multilingual, XAI, cross-dataset evaluation, ONNX | P2 |

Nonfunctional: modular interfaces, reproducible experiments, privacy by default, automated tests, explicit errors, dependency locking, CPU fallback, resource profiling, usable UI. Set numerical latency and resource targets after profiling; do not promise hard real-time. If live attribution cannot be validated, disclose limitations and agree scope with advisor.

## 2. Architecture and provisional stack
Modular Python backend, separate lightweight web UI. Windows 11, PyCharm, Python 3.11.9 (64-bit) verified in the project virtual environment. The RTX 2050 reports 4096 MiB of VRAM with NVIDIA driver 610.88. Validate package compatibility and GPU execution before selecting the ML stack. PyTorch, FFmpeg, OpenCV, librosa, pytest, scikit-learn; candidate encoders WavLM, compact pretrained face/visual encoder, RoBERTa; faster-whisper for ASR, pyannote.audio for diarization subject to model access/license and resource tests. FastAPI REST/WebSocket and React/TypeScript after offline pipeline; SQLite only if persistence needed. Docker and ONNX optional, not prerequisites. Freeze encoders and cache features initially; train small heads and fusion network. Avoid installing all dependencies at once.

Flow: media ingestion -> timestamps / utterance segmentation / speaker attribution -> modality preprocessing -> encoders + classifier heads -> physical quality and uncertainty features -> masked adaptive fusion -> prediction + weights -> evaluation/UI. Offline MELD speaker labels are metadata, not evidence of live diarization performance. Diarization is not source separation. Multiple visible faces require association to active speaker; if ambiguous, mark visual modality unavailable rather than attributing another face's emotion.

### Interface contracts (proposed)
Utterance: session_id, utterance_id, speaker_id (nullable), start_ms, end_ms, media references, transcript, label (training only). Modality output: modality, availability, feature vector, seven-class logits, quality features, uncertainty features, provenance. Fusion output: probabilities, predicted label, modality weights, speaker_id, timestamps, processing latency, status. All missing -> explicit abstention, never uniform weights disguised as prediction. Define schemas and tests before implementation.

## 3. Data and evaluation
Candidate MELD: https://affective-meld.github.io/ ; https://github.com/declare-lab/MELD ; paper https://aclanthology.org/P19-1050/ . Verify access, license, checksums/manifest, actual counts, labels and official splits before use. Seven candidate labels: neutral, joy, surprise, anger, sadness, disgust, fear. Keep official train/dev/test dialogue splits, never fit normalization/calibration on test, never tune on test. Check missing/corrupt clips, duplicates and split leakage. Do not redistribute raw Friends footage or model weights without permission. Keep data local and ignored by Git. MELD is English scripted dialogue; generalization to natural live conversations is unproven.

Use reference transcripts as an explicitly labeled oracle condition; run ASR for realistic text condition. ASR confidence proxies (e.g. average log probability) are not calibrated accuracy; WER requires reference text and is offline evaluation only. Audio quality: clipping, RMS, estimated SNR (method documented; no clean reference at inference). Visual: brightness, blur, face confidence and visibility. Text: ASR reliability proxies, missing/empty text. Uncertainty: entropy or calibrated probabilities, distinct from physical quality. Fit calibration on held-out training/development data, not test. Normalize quality features using training data only.

### Fusion design (candidate, not validated novelty)
Start with aligned seven-class logits or embeddings from frozen encoders. Train a small gating network using modality representations, quality features, uncertainty and availability; mask absent modalities before softmax, weights sum to one over available modalities. Weighted logits followed by softmax is a simple initial design. Handle all-missing separately. Train with reproducible modality dropout and controlled corruption; compare against matched capacity quality-blind gate, equal weights and three unimodal models. Ablate quality and uncertainty separately if time permits. Do not claim weights are causal explanations or that method is novel until verified.

### Experiments
- Clean inputs; audio noise/clipping, visual blur/low light, text corruption or ASR errors; missing single and multiple modalities. Document severity, random seeds and actual corruption method. Same test samples/conditions for all models.
- Metrics: accuracy, Macro-F1, per-class F1, confusion matrix, latency (median/p95, hardware, batch/window), optional calibration error. Report failures and negative results. Multiple seeds if feasible; report variability. Save configs, checkpoint IDs, split manifest, code commit, metrics and environment.
- Live demo: separate consented or permitted sample, evaluate speaker attribution and end-to-end delay; avoid retaining raw personal media by default. Offline MELD performance does not establish live performance.

## 4. Repository layout (create incrementally)
```text
tetraspect/
  backend/app/{api,core,audio,vision,text,diarization,quality,fusion,inference,evaluation,schemas}/
  backend/tests/
  frontend/
  configs/
  scripts/
  data/             # ignored raw/processed data; tracked documentation only
  models/           # ignored weights; tracked manifests only
  experiments/
  results/          # small sanitized metrics only in git
  docs/technical/
  docs/academic/
  README.md
  .gitignore
  .env.example
  pyproject.toml
```
Use one dependency management approach after environment checks. Keep raw datasets, model weights, API keys, and sensitive data off GitHub. Configure .gitignore for local dataset and model directories, secret files (including .env), local sensitive data, virtual environments, and caches. Track only safe documentation, manifests, sanitized metrics, and placeholder-only .env.example where applicable. Verify ignore rules and review staged changes before committing. Do not add a license during bootstrap. Revisit licensing after reviewing third-party and university IP conditions.

## 5. Documentation
Create incrementally: PROJECT_SCOPE.md, REQUIREMENTS.md, ARCHITECTURE.md, DEVELOPMENT_PLAN.md, DECISION_LOG.md, EXPERIMENT_LOG.md, PROJECT_DIARY.md, REFERENCE_MATRIX.md, ORIGINAL_CONTRIBUTION.md, ETHICS_AND_PRIVACY.md, AI_USAGE_LOG.md. Record decisions with date, alternatives, rationale and verification; experiments with reproducibility details. Keep verified references in Zotero, with DOI/publisher and actual supporting section. Do not fabricate citations. Academic report and publication are distinct deliverables.

## 6. Implementation order and gates
1. Bootstrap: public repository, clone, Python venv, hardware/tool inventory, minimal package and smoke test, gitignore, compact README and docs. Gate: clean test and commit.
2. Dataset: verify terms/access, manifest, official splits, sample audit, reproducible preprocessing. Gate: validated sample and split tests.
3. Unimodal: audio first, then text and vision; feature cache, shared labels, training heads, metrics. Gate: each runs independently and reports baseline.
4. Quality and uncertainty: implement and test features under controlled perturbations. Gate: missing/invalid cases and quality response verified.
5. Fusion: equal-weight baseline, learned quality-blind gate, proposed quality-aware gate; masking tests, train/evaluate. Gate: reproducible comparative results, regardless of improvement.
6. Live: ASR, diarization, active speaker association, synchronized buffering, latency profiling; use conservative fallback. Gate: demonstrable speaker-attributed pipeline and measured limitations.
7. API/UI: REST offline, WebSocket live, show labels, confidence, quality and weights; error handling. Gate: end-to-end demo.
8. Final evaluation, report, poster, jury demo and backup video. Verify official deadlines and submission rules with advisor.

## 7. Collaboration rules
Work in Turkish, code and repo documentation in English by default. Give one manageable step at a time with exact PowerShell commands and file paths; explain purpose, expected output and tests. Wait for actual user outputs before claiming success. No invented package versions, test results, commits or source claims. Review errors before proceeding. Commit each verified milestone with meaningful English message. Keep main stable; use feature branches where useful. Do not reuse HRAI code blindly. User performs local commands unless explicit tool access is available.

## 8. Open decisions / blockers
The public repository and Python 3.11.9 virtual environment are in place. Trademark clearance has not been verified. Dataset license/access and model licenses not confirmed. Exact model choices, dependency compatibility, GPU execution, latency targets and active-speaker method require testing. UI/persistence choices are provisional. Academic novelty not established. Confirm official jury and submission requirements with the advisor.
