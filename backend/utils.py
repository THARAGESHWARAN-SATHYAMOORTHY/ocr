"""Generic helpers shared across the backend."""

# External Imports
import re
from pathlib import Path
from uuid import uuid4

# Dataflo Imports
from config import MEDIA_DIR


def clean_markdown(text: str) -> str:
    """Collapse excess blank lines left over by rewrites."""
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def new_request_dir() -> Path:
    path: Path = MEDIA_DIR / uuid4().hex
    path.mkdir(parents=True, exist_ok=True)
    return path
