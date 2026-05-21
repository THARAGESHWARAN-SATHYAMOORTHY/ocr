"""PaddleOCR-VL pipeline initialization."""

# External Imports
from paddleocr import PaddleOCRVL

# Dataflo Imports
from config import MLX_MODEL_NAME, MLX_SERVER_URL


def build_pipeline() -> PaddleOCRVL:
    print("Initializing OCR pipeline with MLX-VLM backend...")
    pipeline = PaddleOCRVL(
        vl_rec_backend="mlx-vlm-server",
        vl_rec_server_url=MLX_SERVER_URL,
        vl_rec_api_model_name=MLX_MODEL_NAME,
        use_doc_orientation_classify=True,
        use_doc_unwarping=True,
    )
    print("Pipeline ready!")
    return pipeline


pipeline = build_pipeline()
