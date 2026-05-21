"""High-level OCR operations called by the UI layer."""

# External Imports
import json
import tempfile
import time

# Dataflo Imports
from backend.encoders import NumpyEncoder
from backend.extractors import extract_markdown_from_result, extract_vis_image
from backend.pipeline import pipeline
from backend.utils import clean_markdown, new_request_dir


def parse_document(file, enable_chart, enable_unwarping, enable_orientation, enable_layout):
    if file is None:
        return "Please upload an image or PDF first.", None, "", "", None, "No file uploaded."

    file_path = file if isinstance(file, str) else file.name
    request_dir = new_request_dir()
    start = time.time()

    output = pipeline.predict(
        file_path,
        use_chart_recognition=enable_chart,
        use_doc_unwarping=enable_unwarping,
        use_doc_orientation_classify=enable_orientation,
        use_layout_detection=enable_layout,
    )
    results = list(output)
    elapsed = time.time() - start

    md_parts = []
    for i, res in enumerate(results):
        page_dir = request_dir / f"page_{i}"
        md = extract_markdown_from_result(res, page_dir)
        if md:
            md_parts.append(clean_markdown(md))
    markdown_output = "\n\n---\n\n".join(md_parts) if md_parts else "_No content extracted._"

    json_parts = [res.json for res in results]
    json_output = json.dumps(json_parts, indent=2, ensure_ascii=False, cls=NumpyEncoder)

    vis_image = None
    for res in results:
        vis_image = extract_vis_image(res)
        if vis_image:
            break

    with tempfile.NamedTemporaryFile(delete=False, suffix=".md", mode="w", encoding="utf-8") as tmp:
        tmp.write(markdown_output)
        tmp_path = tmp.name

    status = f"Done in **{elapsed:.1f}s** — {len(results)} page(s) parsed."
    return markdown_output, vis_image, markdown_output, json_output, tmp_path, status


def recognize_element(file, task_type):
    if file is None:
        return "Please upload an image first.", ""

    file_path = file if isinstance(file, str) else file.name
    prompt_map = {
        "Text (OCR)": "ocr",
        "Table": "table",
        "Formula": "formula",
        "Chart": "chart",
        "Seal / Stamp": "seal",
    }
    prompt = prompt_map.get(task_type, "ocr")
    request_dir = new_request_dir()

    start = time.time()
    output = pipeline.predict(file_path, use_layout_detection=False, prompt_label=prompt)
    results = list(output)
    elapsed = time.time() - start

    md_parts = []
    for i, res in enumerate(results):
        page_dir = request_dir / f"page_{i}"
        md = extract_markdown_from_result(res, page_dir)
        if md:
            md_parts.append(clean_markdown(md))

    json_parts = [res.json for res in results]
    markdown_output = "\n\n".join(md_parts) if md_parts else "_No content extracted._"
    json_output = json.dumps(json_parts, indent=2, ensure_ascii=False, cls=NumpyEncoder)

    return f"Done in **{elapsed:.1f}s**\n\n{markdown_output}", json_output
