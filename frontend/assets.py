"""Static HTML, CSS and JS injected into the Gradio app."""

from config import FAVICON_PATH, LOGO_PATH

_LOGO_URL = f"/gradio_api/file={LOGO_PATH}"
_FAVICON_URL = f"/gradio_api/file={FAVICON_PATH}?v={int(FAVICON_PATH.stat().st_mtime)}"

HEADER = f"""
<div style="display:flex; align-items:center; justify-content:center; gap:24px; padding: 16px 0 8px 0;">
    <img src="{_LOGO_URL}" alt="OCR" style="height: 72px; width: auto;" />
    <h1 style="margin:0; font-size:2.25rem; font-weight:700;">OCR</h1>
</div>
"""

_FAVICON_HEAD = f"""
<link rel="icon" type="image/png" href="{_FAVICON_URL}" />
<link rel="shortcut icon" type="image/png" href="{_FAVICON_URL}" />
<link rel="apple-touch-icon" type="image/png" href="{_FAVICON_URL}" />
<script>
(function () {{
    const href = "{_FAVICON_URL}";
    document.querySelectorAll("link[rel~='icon']").forEach((el) => {{
        if (el.getAttribute("href") !== href) el.remove();
    }});
    const link = document.createElement("link");
    link.rel = "icon";
    link.type = "image/png";
    link.href = href;
    document.head.appendChild(link);
}})();
</script>
"""

HIDE_SETTINGS_SECTIONS_JS = _FAVICON_HEAD + """
<script>
(function () {
    const HIDDEN_PREFIXES = ["Language", "Screen Studio"];
    const hide = () => {
        document.querySelectorAll("div.banner-wrap").forEach((el) => {
            const h2 = el.querySelector("h2");
            if (!h2) return;
            const title = h2.textContent.trim();
            if (HIDDEN_PREFIXES.some((p) => title.startsWith(p))) {
                el.style.display = "none";
            }
        });
    };
    const observer = new MutationObserver(hide);
    const start = () => {
        hide();
        observer.observe(document.body, { childList: true, subtree: true });
    };
    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", start);
    } else {
        start();
    }
})();
</script>
"""

CUSTOM_CSS = """
footer {
    position: fixed !important;
    top: 12px !important;
    right: 12px !important;
    z-index: 1000 !important;
    margin: 0 !important;
    padding: 0 !important;
    border: none !important;
    background: transparent !important;
    display: flex !important;
    justify-content: flex-end !important;
    align-items: center !important;
    min-height: 0 !important;
}
footer > *:not(button.settings) { display: none !important; }
footer button.settings {
    background: var(--background-fill-secondary, rgba(0,0,0,0.4)) !important;
    border-radius: 9999px !important;
    padding: 8px !important;
    gap: 0 !important;
}
footer button.settings > :not(img) { display: none !important; }
"""
