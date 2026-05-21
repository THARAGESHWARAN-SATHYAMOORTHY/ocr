"""Gradio UI definition for OCR."""

# External Imports
import gradio as gr

# Dataflo Imports
from backend.ocr_service import parse_document, recognize_element
from frontend.assets import CUSTOM_CSS, HEADER, HIDE_SETTINGS_SECTIONS_JS


def build_demo() -> gr.Blocks:
    with gr.Blocks(title="OCR", head=HIDE_SETTINGS_SECTIONS_JS, css=CUSTOM_CSS) as demo:
        gr.HTML(HEADER)

        with gr.Tabs():
            with gr.TabItem("Document Parsing"):
                with gr.Row():
                    with gr.Column(scale=1):
                        doc_file = gr.File(
                            label="Upload Image or PDF",
                            file_types=[".png", ".jpg", ".jpeg", ".bmp", ".tiff", ".pdf"],
                            type="filepath",
                        )
                        with gr.Row():
                            enable_chart = gr.Checkbox(label="Chart parsing", value=False)
                            enable_unwarping = gr.Checkbox(label="Document unwarping", value=False)
                        with gr.Row():
                            enable_orientation = gr.Checkbox(
                                label="Orientation classify", value=False
                            )
                            enable_layout = gr.Checkbox(label="Layout detection", value=True)

                        parse_btn = gr.Button("Parse Document", variant="primary", size="lg")
                        doc_status = gr.Markdown()

                    with gr.Column(scale=2):
                        with gr.Tabs():
                            with gr.TabItem("Markdown Preview"):
                                doc_md_preview = gr.Markdown()
                            with gr.TabItem("Visualization"):
                                doc_vis_image = gr.Image(
                                    label="Layout & OCR Visualization", type="pil"
                                )
                            with gr.TabItem("Markdown Source"):
                                doc_md_source = gr.Code(
                                    label="Raw Markdown", language="markdown", lines=20
                                )
                            with gr.TabItem("JSON Output"):
                                doc_json = gr.Code(
                                    label="Structured JSON", language="json", lines=20
                                )
                        doc_download = gr.File(label="Download Markdown")

                parse_btn.click(
                    fn=parse_document,
                    inputs=[
                        doc_file,
                        enable_chart,
                        enable_unwarping,
                        enable_orientation,
                        enable_layout,
                    ],
                    outputs=[
                        doc_md_preview,
                        doc_vis_image,
                        doc_md_source,
                        doc_json,
                        doc_download,
                        doc_status,
                    ],
                )

            with gr.TabItem("Element-level Recognition"):
                with gr.Row():
                    with gr.Column(scale=1):
                        elem_file = gr.File(
                            label="Upload Cropped Element Image",
                            file_types=[".png", ".jpg", ".jpeg", ".bmp", ".tiff"],
                            type="filepath",
                        )
                        task_type = gr.Radio(
                            choices=["Text (OCR)", "Table", "Formula", "Chart", "Seal / Stamp"],
                            value="Text (OCR)",
                            label="Recognition Task",
                        )
                        elem_btn = gr.Button("Recognize Element", variant="primary", size="lg")

                    with gr.Column(scale=2), gr.Tabs():
                        with gr.TabItem("Markdown Preview"):
                            elem_md = gr.Markdown()
                        with gr.TabItem("JSON Output"):
                            elem_json = gr.Code(label="Structured JSON", language="json", lines=20)

                elem_btn.click(
                    fn=recognize_element,
                    inputs=[elem_file, task_type],
                    outputs=[elem_md, elem_json],
                )

    return demo
