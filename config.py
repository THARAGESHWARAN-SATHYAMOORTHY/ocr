"""Application configuration."""

# External Imports
import os
from pathlib import Path

os.environ["PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK"] = "True"

MLX_SERVER_URL = "http://localhost:8111/"
MLX_MODEL_NAME = "PaddlePaddle/PaddleOCR-VL-1.5"

SERVER_NAME = "0.0.0.0"
SERVER_PORT = 7860

MEDIA_DIR = (Path(__file__).parent / ".ocr_media").resolve()
MEDIA_DIR.mkdir(parents=True, exist_ok=True)

STATIC_DIR = (Path(__file__).parent / "frontend" / "static").resolve()
LOGO_PATH = STATIC_DIR / "ocr_logo.png"
FAVICON_PATH = STATIC_DIR / "ocr_favicon.png"
