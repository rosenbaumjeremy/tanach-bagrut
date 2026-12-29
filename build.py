"""Build index.html from content/he and content/en.

Usage: pip install markdown-it-py && python build.py
Both languages must keep the same headings, tables and lists; the build stops if they differ.
"""
import html, pathlib, re, sys
from markdown_it import MarkdownIt

ROOT = pathlib.Path(__file__).parent
BOOKS = [
    ("avraham", ["avraham"], "בראשית: אברהם", "Bereishit: Avraham"),
    ("yaakov", ["yaakov"], "בראשית: יעקב", "Bereishit: Yaakov"),
    ("yosef", ["yosef"], "בראשית: יוסף", "Bereishit: Yosef"),
    ("yeshayahu", ["yeshayahu", "yeshayahu-plus"], "ישעיהו", "Yeshayahu"),
    ("yona", ["yona"], "יונה", "Yona"),
    ("tehilim", ["tehilim"], "תהלים", "Tehilim"),
    ("rut", ["rut"], "רות", "Rut"),
]
NIK = "\u0591-\u05c7"
md = MarkdownIt("commonmark").enable("table")


def render(text, lang):
    # A quote mark between Hebrew letters is an abbreviation (רש"י), not a quotation.
    text = re.sub(rf"(?<=[א-ת{NIK}])\"(?=[א-ת](?![א-ת{NIK}']))", "״", text)
    out = md.render(text)

    def quote(m):
        s = m.group(1)
        if s.count("<strong>") != s.count("</strong>") or not re.search("[א-ת]", s):
            return m.group(0)
        return f'<bdi class="q" lang="he" dir="rtl">"{s}"</bdi>'

    out = re.sub(r"&quot;((?:(?!&quot;|</?(?:p|li|td|th|h\d)).)+)&quot;", quote, out)
    badge = '5 יח״ל' if lang == "he" else "5 units"
    out = out.replace("<strong>[5]</strong>", "[5]").replace("[5]", f'<span class="five">{badge}</span>')
    out = re.sub(r"\((העמקה|Enrichment)([^()<]*)\)", r'<span class="enr">\1\2</span>', out)
    return out.replace("<table>", '<div class="tbl"><table>').replace("</table>", "</table></div>")


def self_test(h):
    """Pair each question with its answer so the answer stays hidden until tapped."""
    pat = re.compile(r"<h3>(?:שאלות|Questions)</h3>\s*<ol>(.*?)</ol>\s*<h3>(?:תשובות בקצרה|Short answers)</h3>\s*<ol>(.*?)</ol>", re.S)

    def pair(m):
        q, a = (re.findall(r"<li>(.*?)</li>", x, re.S) for x in m.groups())
        if len(q) != len(a):
            sys.exit("Questions and answers do not match")
        return "".join(
            f'<details><summary><span class="n">{i}</span><span>{x.strip()}</span></summary><div class="a">{y.strip()}</div></details>'
            for i, (x, y) in enumerate(zip(q, a), 1))
    return pat.sub(pair, h)


def shape(h):
    return re.findall(r"<(h[1-3]|tr|li|details)\b", h)


nav, body = [], []
for book, files, he, en in BOOKS:
    pages = {}
    for lang in ("he", "en"):
        h = "".join(self_test(render((ROOT / "content" / lang / f"{f}.md").read_text("utf-8"), lang)) for f in files)
        first = h.index("<h1>") + 4
        pages[lang] = h[:first] + h[first:].replace("<h1>", '<h1 class="part">')
    if shape(pages["he"]) != shape(pages["en"]):
        sys.exit(f"{book}: the Hebrew and English versions have different structures")
    for lang, title in (("he", he), ("en", en)):
        items, n = [], 0

        def head(m):
            global_n[0] += 1
            tag, inner = m.group(1), m.group(2)
            label = re.sub(r"<[^>]+>", "", inner)
            link = f'<a href="#{book}/{global_n[0]}">{label}</a>'
            items.append(f'<li class="grp">{label}</li>' if "part" in tag else f"<li>{link}</li>")
            return f'<{tag} id="{lang}-{book}-{global_n[0]}">{inner}</{tag[:2]}>'

        global_n = [0]
        page = re.sub(r'<(h2|h1 class="part")>(.*?)</h[12]>', head, pages[lang])
        attrs = 'lang="he" dir="rtl"' if lang == "he" else 'lang="en" dir="ltr"'
        nav.append(f'<div data-l="{lang}"><a class="book" data-book="{book}" href="#{book}">{html.escape(title)}</a><ul>{"".join(items)}</ul></div>')
        body.append(f'<article data-l="{lang}" data-book="{book}" {attrs}>\n{page}</article>')

out = (ROOT / "template.html").read_text("utf-8").replace("<!--NAV-->", "\n".join(nav)).replace("<!--BOOKS-->", "\n".join(body))
(ROOT / "index.html").write_text(out, "utf-8")
print(f"index.html: {len(out.encode()) // 1024} KB")
