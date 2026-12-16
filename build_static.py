"""
Собирает весь сайт в ОДИН файл dist/index.html (стили, скрипты, контент и картинки внутри).
Такой файл можно открыть двойным кликом, отправить или выложить на любой хостинг (GitHub Pages и т.п.).

    python build_static.py
"""
from __future__ import annotations

import base64
import json
import mimetypes
import re
from pathlib import Path

from app import BASE, app, load_content

DIST = BASE / "dist"


def data_uri(rel: str) -> str:
    """static/... → data:...;base64 (если файла нет — оставляем путь как есть)."""
    p = BASE / rel.lstrip("/")
    if not p.is_file():
        return rel
    mime = mimetypes.guess_type(p.name)[0] or "application/octet-stream"
    return f"data:{mime};base64,{base64.b64encode(p.read_bytes()).decode()}"


def inline_media(obj):
    """Рекурсивно заменяет пути к локальным картинкам/гифкам/музыке в контенте на data URI."""
    if isinstance(obj, dict):
        return {k: inline_media(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [inline_media(v) for v in obj]
    if isinstance(obj, str) and obj.startswith("static/") and (BASE / obj).is_file():
        return data_uri(obj)
    return obj


def build() -> Path:
    with app.test_request_context("/"):
        from flask import render_template
        from app import custom_font

        content = inline_media(load_content())
        data = json.dumps(content, ensure_ascii=False).replace("</", "<\\/")
        font = custom_font()
        if font:
            font = {**font, "url": data_uri(font["url"])}
        html = render_template("index.html", content_json=data,
                               title=content.get("meta", {}).get("title", "A Galaxy of Love"), font=font)

    def css(m):
        return "<style>\n" + (BASE / m.group(1)).read_text(encoding="utf-8") + "\n</style>"

    def js(m):
        code = (BASE / m.group(1)).read_text(encoding="utf-8").replace("</script", "<\\/script")
        return "<script>\n" + code + "\n</script>"

    html = re.sub(r'<link rel="stylesheet" href="(static/[^"]+\.css)">', css, html)
    html = re.sub(r'<script src="(static/[^"]+\.js)"></script>', js, html)
    DIST.mkdir(exist_ok=True)
    out = DIST / "index.html"
    out.write_text(html, encoding="utf-8")
    return out


if __name__ == "__main__":
    out = build()
    print(f"готово: {out}  ({out.stat().st_size / 1024:.0f} КБ)")
