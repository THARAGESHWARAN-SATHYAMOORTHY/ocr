"""
OCR Local Web UI
================
Usage:
    Terminal 1:  mlx_vlm.server --port 8111
    Terminal 2:  python main.py
    Browser:     http://localhost:7860
"""

# Dataflo Imports
from config import FAVICON_PATH, MEDIA_DIR, SERVER_NAME, SERVER_PORT, STATIC_DIR
from frontend.ui import build_demo


def main() -> None:
    demo = build_demo()
    demo.launch(
        server_name=SERVER_NAME,
        server_port=SERVER_PORT,
        share=False,
        show_error=True,
        allowed_paths=[str(MEDIA_DIR), str(STATIC_DIR)],
        favicon_path=str(FAVICON_PATH),
    )


if __name__ == "__main__":
    main()
