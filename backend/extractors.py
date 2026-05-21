"""Helpers to pull markdown and visualization images out of pipeline results."""

# External Imports
import re
import tempfile
from pathlib import Path

_MD_IMG_RE = re.compile(r"(!\[[^\]]*\]\()([^)]+)(\))")
_HTML_IMG_RE = re.compile(
    r"""(<img\b[^>]*\bsrc\s*=\s*["'])([^"']+)(["'][^>]*>)""",
    re.IGNORECASE,
)
_EXTERNAL_PREFIXES = ("http://", "https://", "data:", "/gradio_api/file=", "/file=")


def _rewrite_image_paths(md: str, base_dir: Path) -> str:
    """Point local image refs at Gradio's file server; drop ones that don't exist."""

    def resolve(src: str) -> str | None:
        if src.startswith(_EXTERNAL_PREFIXES):
            return src
        candidate = (base_dir / src).resolve()
        if candidate.exists():
            return f"/gradio_api/file={candidate}"
        return None

    def sub_md(m: re.Match) -> str:
        fixed = resolve(m.group(2))
        return f"{m.group(1)}{fixed}{m.group(3)}" if fixed else ""

    def sub_html(m: re.Match) -> str:
        fixed = resolve(m.group(2))
        return f"{m.group(1)}{fixed}{m.group(3)}" if fixed else ""

    md = _MD_IMG_RE.sub(sub_md, md)
    md = _HTML_IMG_RE.sub(sub_html, md)
    return md


def extract_markdown_from_result(res, output_dir: Path | None = None) -> str:
    """Try multiple ways to extract markdown content from a result.

    When ``output_dir`` is given, prefer ``save_to_markdown`` so that images are
    written next to the markdown and their paths can be rewritten to URLs that
    Gradio serves.
    """
    if output_dir is not None:
        try:
            output_dir.mkdir(parents=True, exist_ok=True)
            res.save_to_markdown(save_path=str(output_dir))
            for f in sorted(output_dir.rglob("*.md")):
                content = f.read_text(encoding="utf-8")
                if content.strip():
                    return _rewrite_image_paths(content, f.parent)
        except Exception:
            pass

    try:
        md_data = res.markdown
        if isinstance(md_data, str) and md_data.strip():
            return md_data
        if isinstance(md_data, dict):
            for key in ["markdown", "md", "content", "text"]:
                if key in md_data and md_data[key]:
                    return md_data[key]
    except Exception:
        pass

    try:
        data = res.json
        if isinstance(data, dict) and "res" in data:
            data = data["res"]
        parsing_list = data.get("parsing_res_list", [])
        if parsing_list:
            parts = []
            for block in parsing_list:
                label = block.get("block_label", "")
                content = block.get("block_content", "")
                if not content:
                    continue
                if label in ("doc_title", "paragraph_title", "figure_title"):
                    parts.append(f"## {content}\n")
                elif label == "table":
                    parts.append(f"\n{content}\n")
                elif label in ("header", "footer", "number"):
                    continue
                else:
                    parts.append(content)
            return "\n\n".join(parts)
    except Exception:
        pass

    return ""


def extract_vis_image(res):
    """Try multiple ways to get the visualization image."""
    try:
        img_data = res.img
        if isinstance(img_data, dict):
            for key in ["ocr_res_img", "layout_img", "vis_img"]:
                if key in img_data and img_data[key] is not None:
                    return img_data[key]
        elif img_data is not None:
            return img_data
    except Exception:
        pass

    try:
        tmp_dir = tempfile.mkdtemp()
        res.save_to_img(save_path=tmp_dir)
        from PIL import Image

        for ext in ["*.png", "*.jpg"]:
            for f in Path(tmp_dir).glob(ext):
                return Image.open(f)
        for f in Path(tmp_dir).rglob("*.png"):
            return Image.open(f)
    except Exception:
        pass

    return None
