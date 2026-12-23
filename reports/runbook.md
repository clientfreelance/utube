# Runbook (no scheduler is configured)
To continue, open a session and say one of: RESEARCH NICHE, CREATE EPISODE E002, REVIEW STUDIO, WEEKLY REVIEW.
State lives in state/run.json. Re-render with:

    pip install -r production/requirements.txt
    # download kokoro-v1.0.onnx and voices-v1.0.bin from
    # https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0
    python production/render.py --models <dir>

Needs ffmpeg and the Inter font (fonts-inter).
