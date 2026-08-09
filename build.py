#!/usr/bin/env python3
"""WeekFit 官网静态生成器。

语言扩充性是第一约束(照 App 的 String Catalog 心智):
  · 一种语言 = locales/<code>.json 一个文件,内含 _meta {code, name, order}。
  · 加语言:丢一个新 JSON 进 locales/ 再跑 `python3 build.py`,零代码改动。
  · 缺失的 key 自动回落英文(和 App 的 Loc() 行为一致)。
  · hreflang alternates、语言切换器、每页每语言输出目录全部自动生成。

输出结构(order 最小的语言在站点根,其余在 /<code>/ 下):
  /            /privacy/            /terms/            /support/
  /vi/         /vi/privacy/         /vi/terms/         /vi/support/
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent
SITE_URL = "https://weekfit.net"

PAGES = {
    # slug -> (template, title_key)
    "": ("landing.html", None),
    "privacy": ("legal.html", "privacy_title"),
    "terms": ("legal.html", "terms_title"),
    "support": ("support.html", "support_title"),
}


def load_locales():
    locales = []
    for f in sorted((ROOT / "locales").glob("*.json")):
        if f.name.startswith("_"):
            continue
        data = json.loads(f.read_text())
        meta = data.get("_meta")
        assert meta and meta.get("code"), f"{f.name} 缺 _meta.code"
        locales.append(data)
    locales.sort(key=lambda d: d["_meta"].get("order", 99))
    return locales


def md_to_html(md: str) -> str:
    """极简 markdown:**bold**、• 列表、双换行分段。首段 **标题** 提升为 h2。"""
    md = md.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    md = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", md)
    blocks = md.split("\n\n")
    out = []
    for i, block in enumerate(blocks):
        lines = block.split("\n")
        if i == 0 and block.startswith("<strong>"):
            out.append("<h2>" + re.sub(r"</?strong>", "", block) + "</h2>")
            continue
        bullets = [l for l in lines if l.startswith("• ")]
        if bullets:
            html = ""
            plain = [l for l in lines if not l.startswith("• ")]
            if plain:
                html += "<p>" + "<br>".join(plain) + "</p>"
            html += "<ul>" + "".join(f"<li>{b[2:]}</li>" for b in bullets) + "</ul>"
            out.append(html)
        else:
            out.append("<p>" + "<br>".join(lines) + "</p>")
    return "<section>" + "".join(out) + "</section>"


def render(template: str, values: dict) -> str:
    def sub(m):
        return str(values.get(m.group(1), m.group(0)))
    return re.sub(r"\{\{(\w+)\}\}", sub, template)


def page_url(code: str, slug: str, is_default: bool) -> str:
    path = "" if is_default else f"{code}/"
    if slug:
        path += f"{slug}/"
    return f"{SITE_URL}/{path}"


def main():
    locales = load_locales()
    default = locales[0]["_meta"]["code"]
    en = locales[0]
    templates = {n: (ROOT / "templates" / n).read_text() for n in
                 ["base.html", "landing.html", "legal.html", "support.html"]}

    for loc in locales:
        code = loc["_meta"]["code"]
        is_default = code == default
        out_base = ROOT if is_default else ROOT / code

        for slug, (tpl_name, title_key) in PAGES.items():
            # key 缺失回落英文(同 App 的 Loc() 行为)
            values = {**en, **{k: v for k, v in loc.items() if v}}
            values["lang"] = code
            values["root"] = "../" * ((0 if is_default else 1) + (1 if slug else 0))
            values["home"] = values["root"] + ("" if is_default else f"{code}/")
            values["canonical"] = page_url(code, slug, is_default)
            values["site_url"] = SITE_URL

            # hreflang alternates(含 x-default)
            tags = []
            for alt in locales:
                alt_code = alt["_meta"]["code"]
                url = page_url(alt_code, slug, alt_code == default)
                tags.append(f'<link rel="alternate" hreflang="{alt_code}" href="{url}">')
            tags.append(f'<link rel="alternate" hreflang="x-default" href="{page_url(default, slug, True)}">')
            values["hreflang_tags"] = "\n".join(tags)

            # 语言切换器(切到对方语言的同一页)
            sw = []
            for alt in locales:
                alt_code = alt["_meta"]["code"]
                name = alt["_meta"]["name"]
                url = page_url(alt_code, slug, alt_code == default)
                cls = ' class="on"' if alt_code == code else ""
                sw.append(f'<a{cls} href="{url}" lang="{alt_code}">{name}</a>')
            values["lang_switcher"] = "".join(sw)

            # 页面内容
            if tpl_name == "legal.html":
                sections_key = "privacy_sections" if slug == "privacy" else "terms_sections"
                values["doc_title"] = values[title_key]
                values["doc_sections"] = "".join(md_to_html(s["md"]) for s in loc.get(sections_key) or en[sections_key])
            content = render(templates[tpl_name], values)
            values["content"] = content
            values["page_title"] = (values[title_key] + " · WeekFit") if title_key else values["meta_title"]

            html = render(templates["base.html"], values)
            out_dir = out_base / slug if slug else out_base
            out_dir.mkdir(parents=True, exist_ok=True)
            (out_dir / "index.html").write_text(html)
            print(f"✓ {code}  /{'' if is_default else code + '/'}{slug + '/' if slug else ''}")

    print(f"\n{len(locales)} 种语言 × {len(PAGES)} 页生成完毕。加语言 = locales/ 里加一个 JSON 再跑本脚本。")


if __name__ == "__main__":
    main()
