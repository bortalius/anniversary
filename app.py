"""
A Galaxy of Love — сайт-открытка на Flask.

Запуск:
    pip install -r requirements.txt
    python app.py                 # http://127.0.0.1:5000
    python app.py --host 0.0.0.0  # открыть с телефона в той же сети

Весь текст (надписи, баннеры, даты) лежит в content.json —
правьте его, перезагружайте страницу, сервер перезапускать не нужно.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from flask import Flask, abort, jsonify, render_template

BASE = Path(__file__).resolve().parent
CONTENT_FILE = BASE / "content.json"
FONT_DIR = BASE / "static" / "fonts"
FONT_EXT = (".woff2", ".woff", ".otf", ".ttf")

app = Flask(__name__, static_folder="static", template_folder="templates")


def load_content() -> dict:
    """Читает content.json при каждом запросе, чтобы правки были видны сразу."""
    try:
        return json.loads(CONTENT_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:  # подсказка, где ошибка в JSON
        abort(500, f"content.json: ошибка в строке {exc.lineno}, столбце {exc.colno}: {exc.msg}")


def custom_font() -> dict | None:
    """Если положить свой каллиграфический шрифт в static/fonts/calligraphy.*, он подключится сам."""
    for ext in FONT_EXT:
        f = FONT_DIR / f"calligraphy{ext}"
        if f.exists():
            fmt = {".woff2": "woff2", ".woff": "woff", ".otf": "opentype", ".ttf": "truetype"}[ext]
            return {"url": f"static/fonts/{f.name}", "format": fmt}
    return None


def page_context() -> dict:
    content = load_content()
    # "</" экранируем, чтобы текст из JSON не мог закрыть <script>
    data = json.dumps(content, ensure_ascii=False).replace("</", "<\\/")
    return {
        "content_json": data,
        "title": content.get("meta", {}).get("title", "A Galaxy of Love"),
        "font": custom_font(),
    }


@app.route("/")
def index():
    return render_template("index.html", **page_context())


@app.route("/api/content")
def api_content():
    return jsonify(load_content())


@app.after_request
def no_cache_html(resp):
    if resp.mimetype in ("text/html", "application/json"):
        resp.headers["Cache-Control"] = "no-store"
    return resp


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="A Galaxy of Love")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=5000)
    ap.add_argument("--debug", action="store_true")
    args = ap.parse_args()
    print(f"\n  ♥  открой http://{'localhost' if args.host in ('127.0.0.1', '0.0.0.0') else args.host}:{args.port}\n")
    app.run(host=args.host, port=args.port, debug=args.debug)
