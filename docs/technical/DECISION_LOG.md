# Technical Decision Log

## 001: Use a public repository and defer licensing

- Date: 2026-12-07
- Status: Accepted
- Alternative: Start with a private repository.
- Rationale: Make the source code and project documentation publicly viewable. Defer license selection until university IP and third-party terms are reviewed.
- Verification: The repository was created and cloned. The local `origin` points to `https://github.com/codelyth/tetraspect.git`.

## 002: Keep datasets, model weights, secrets, and sensitive files outside Git

- Date: 2026-12-07
- Status: Accepted
- Alternative: Ignore individual dataset and model file extensions.
- Rationale: Directory-based rules also cover new file formats placed in the designated local directories. Explicit exceptions allow documentation, a model manifest, and placeholder configuration to be tracked.
- Verification: Representative local paths were ignored. The sample configuration, data README, and model manifest paths remained eligible for tracking.

## 003: Use Python 3.11.9 in a project-local virtual environment

- Date: 2026-12-07
- Status: Accepted for bootstrap
- Alternative: Use the system default Python 3.14 interpreter.
- Rationale: Use an explicit interpreter version and isolate TetraSpect dependencies from other projects.
- Verification: The 64-bit Python 3.11.9 interpreter and pip 24.0 both ran from the project-local `.venv`.
- Follow-up: Verify package compatibility and GPU execution before selecting the machine learning stack.
