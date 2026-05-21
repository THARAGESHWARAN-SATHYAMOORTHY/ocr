# OCR Local Web UI

A local Gradio web app for OCR and document parsing, powered by **PaddleOCR-VL** served through an **MLX-VLM** inference server.

- **Backend**: PaddleOCR pipeline + MLX-VLM server (`PaddlePaddle/PaddleOCR-VL-1.5`)
- **Frontend**: Gradio UI (`frontend/ui.py`)
- **Default URLs**: VLM server `http://localhost:8111`, app `http://localhost:7860`

---

## Project structure

```
nm-dot/
├── main.py              # Gradio app entrypoint
├── config.py            # URLs, ports, paths
├── Makefile             # Dev shortcuts (run, lint, format)
├── pyproject.toml       # Ruff config
├── backend/             # OCR pipeline, extractors, encoders
├── frontend/            # Gradio UI + static assets
└── scripts/             # Dev helpers (label_imports.py)
```

---

## Prerequisites

- macOS (Apple Silicon recommended for MLX)
- Python 3.11
- `pip` / `venv`

---

## Setup

1. **Clone & enter the project**
   ```bash
   git clone <repo-url> nm-dot
   cd nm-dot
   ```

2. **Create and activate a virtual environment**
   ```bash
   python3.11 -m venv .venv_paddleocr
   source .venv_paddleocr/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install --upgrade pip
   pip install gradio paddleocr paddlepaddle mlx-vlm
   ```

4. **(Optional) Install dev tooling**
   ```bash
   make install-dev
   ```

---

## Running the app

You need **two terminals**. Activate the venv in both.

### Terminal 1 — VLM inference server

```bash
source .venv_paddleocr/bin/activate
mlx_vlm.server --port 8111
```

This serves the `PaddlePaddle/PaddleOCR-VL-1.5` model on `http://localhost:8111`.

### Terminal 2 — Gradio app

```bash
source .venv_paddleocr/bin/activate
python3 main.py
```

Or via the Makefile:

```bash
make run
```

### Open in browser

```
http://localhost:7860
```

---

## Features

- **Document Parsing**: upload an image or PDF and get Markdown, layout visualization, and structured JSON.
  - Toggles: chart parsing, document unwarping, orientation classify, layout detection
- **Element-level Recognition**: upload a cropped element and recognize Text, Table, Formula, Chart, or Seal/Stamp.

---

## Developer commands

```bash
make help            # List all targets
make run             # Launch the Gradio app
make format          # Auto-format with ruff
make fix             # Auto-fix lint issues
make lint            # Report lint issues
make check           # CI-style format + lint check (no changes)
make label-imports   # Group imports and add # external / # dataflo labels
make all             # fix + label-imports + format (run before committing)
make clean           # Remove __pycache__ and *.pyc
```

---

## Configuration

Edit `config.py` to change defaults:

| Setting          | Default                              | Description                       |
| ---------------- | ------------------------------------ | --------------------------------- |
| `MLX_SERVER_URL` | `http://localhost:8111/`             | VLM inference server URL          |
| `MLX_MODEL_NAME` | `PaddlePaddle/PaddleOCR-VL-1.5`      | Model served by MLX-VLM           |
| `SERVER_NAME`    | `0.0.0.0`                            | Gradio bind host                  |
| `SERVER_PORT`    | `7860`                               | Gradio port                       |
| `MEDIA_DIR`      | `./.ocr_media`                       | Per-request output directory      |

---

## Troubleshooting

- **`Connection refused` on port 8111** — make sure Terminal 1 (`mlx_vlm.server`) is running before starting `main.py`.
- **Port 7860 already in use** — change `SERVER_PORT` in `config.py` or stop the other process.
- **Model download is slow on first run** — `mlx_vlm.server` downloads the model on first request; subsequent runs use the cache.
