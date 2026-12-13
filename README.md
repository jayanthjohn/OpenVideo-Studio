# OpenVideo Studio
Local-first text-to-video proof of concept. CPU demo creates a real H.264 test-pattern MP4, not AI footage. Wan 2.1 runs on explicit Kaggle opt-in or experimental CPU GGUF.
## Run
Install Python 3.10+ and FFmpeg, then run `python server.py` and open http://127.0.0.1:8000. The UI polls job status and downloads completed MP4s. Localhost only; do not expose publicly without authentication and concurrency/rate limits.
## Optional GPU
Check Kaggle's current terms, GPU eligibility, free quota, internet permissions and account verification. Install the official CLI (`pip install kaggle`), configure your own credentials, set KAGGLE_USERNAME and ENABLE_KAGGLE=1, restart the server and explicitly select/confirm Kaggle mode. It submits a private script kernel per request, polls status and downloads the MP4. No retries, quota bypass or paid fallback. A timed-out remote session may remain active: inspect/cancel on Kaggle. Notebook output and prompt reside on Kaggle; avoid sensitive prompts. Model download and dependency compatibility are not yet GPU-validated. T4 compatibility and available RAM may vary.
## GitHub Actions
CPU workflow tests and uploads an explicitly labelled test artifact. Manual Kaggle workflow requires repository secrets KAGGLE_USERNAME and KAGGLE_KEY and explicit confirmation of free quota. Verify standard runner eligibility and available Actions allowance before dispatch. Use Actions run status/logs and downloadable artifacts; the local web UI submits directly to Kaggle, not through Actions. No web-hosted backend or public deployment included.
## Test
`python -m unittest discover -s tests -v`
Model: https://huggingface.co/Wan-AI/Wan2.1-T2V-1.3B-Diffusers
Kaggle CLI: https://github.com/Kaggle/kaggle-api

## Experimental CPU Wan GGUF
Run **Wan CPU GGUF benchmark** in Actions (standard public Ubuntu runner, no secrets, no GPU, 40-minute cap). It builds stable-diffusion.cpp, downloads public Q4 weights and generates 9 frames at 256×256 with 8 steps. Artifacts include inference logs, model checksums and, on success, an H.264 MP4 and ffprobe report. No synthetic fallback. Quality is experimental. For local UI use, build sd-cli from https://github.com/leejet/stable-diffusion.cpp and download the files listed in `.github/workflows/wan-cpu.yml` into `models/`; set `ENABLE_WAN_CPU=1`, `WAN_CPU_CLI` to the executable path and optionally `WAN_CPU_MODELS` to the model directory. Restart the localhost server. The UI uses local inference, not remote Actions dispatch.
