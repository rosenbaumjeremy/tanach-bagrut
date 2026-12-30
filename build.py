"""Build index.html from content/he and content/en.

Usage: pip install markdown-it-py && python build.py
Both languages must keep the same headings, tables and lists; the build stops if they differ.
"""
import html, json, pathlib, re, sys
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
# Which verses open under each chapter heading: (English book, Hebrew name, English name, [(chapter, first, last)])
G, I, J, P, R = ("Genesis", "בראשית", "Bereishit"), ("Isaiah", "ישעיהו", "Yeshayahu"), ("Jonah", "יונה", "Yona"), ("Psalms", "תהלים", "Tehilim"), ("Ruth", "רות", "Rut")
PEREK = {
    "avraham": (G, [[(12,)], [(15,)], [(17,)], [(18,)], [(22,)]]),
    "yaakov": (G, [[(25,)], [(27,), (28, 1, 9)], [(28, 10, 22)], [(32,), (33,)]]),
    "yosef": (G, [[(37,)], [(42, 1, 25)], [(42, 26, 38), (43,)], [(44,)], [(45,)], [(50,)]]),
    "yeshayahu": (I, [[(1,)], [(2,)], [(5,)], [(11,)], [(54,)], [(58,)]]),
    "yeshayahu-plus": (I, [[(6,)], [(7,)], [(10,)]]),
    "yona": (J, [[(1,)], [(2,)], [(3,)], [(4,)]]),
    "tehilim": (P, [[(121,)], [(126,)], [(130,)]]),
    "rut": (R, [[(1,)], [(2,)], [(3,)], [(4,)]]),
}
CHAPTER_HEAD = re.compile(r"<h2>(?=(?:<span[^>]*>[^<]*</span> )?(?:פרק|פרקים|יונה פרק|תהלים ק|Chapters? \d|Yona chapter|Tehilim \d))(.*?)</h2>")
VERSES = json.loads((ROOT / "content" / "verses.json").read_text("utf-8"))
NIK = "\u0591-\u05c7"
md = MarkdownIt("commonmark").enable("table")


def render(text, lang):
    # A quote mark between Hebrew letters is an abbreviation (רש"י), not a quotation.
    text = re.sub(rf"(?<=[א-ת{NIK}])\"(?=[א-ת](?![א-ת{NIK}']))", "״", text)
    out = links(md.render(text), lang)

    def quote(m):
        s = m.group(1)
        if s.count("<strong>") != s.count("</strong>") or not re.search("[א-ת]", s):
            return m.group(0)
        return f'<bdi class="q" lang="he" dir="rtl">"{s}"</bdi>'

    out = re.sub(r"&quot;((?:(?!&quot;|</?(?:p|li|td|th|h\d)).)+)&quot;", quote, out)
    badge = '5 יח״ל' if lang == "he" else "5 units"
    out = out.replace("<strong>[5]</strong>", "[5]").replace("[5]", f'<span class="five">{badge}</span>')
    out = re.sub(r"\((העמקה|Enrichment)((?:[^()<]|</?a\b[^>]*>)*)\)", r'<span class="enr">\1\2</span>', out)
    return out.replace("<table>", '<div class="tbl"><table>').replace("</table>", "</table></div>")


def gem(n):
    """Hebrew numeral: 15 -> טו."""
    s = "ק" * (n // 100)
    n %= 100
    if n in (15, 16):
        return s + "ט" + "וז"[n - 15]
    return s + ["", *"יכלמנסעפצ"][n // 10] + ["", *"אבגדהוזחט"][n % 10]


def sefaria(ref, lang):
    # In English show Hebrew beside the translation, since many commentaries have no translation.
    return f'https://www.sefaria.org/{ref}?lang={"he" if lang == "he" else "bi"}'


def links(h, lang):
    tip = "פתיחה בספריא" if lang == "he" else "Open on Sefaria"
    return re.sub(r'<a href="sefaria:([^"]+)">', lambda m: f'<a class="src" href="{sefaria(m.group(1), lang)}" target="_blank" rel="noopener" title="{tip}">', h)


def perek(book, spans, lang):
    """The chapter itself, each verse with a button to Steinsaltz's commentary on it."""
    (ref, he, en), rows, names = book, [], []
    for c, *r in spans:
        text = VERSES[f"{ref}.{c}"]
        a, z = r or (1, len(text))
        part = "" if not r else (f", {gem(a)}–{gem(z)}" if lang == "he" else f":{a}–{z}")
        names.append((gem(c) if lang == "he" else str(c)) + part)
        if len(spans) > 1:
            rows.append(f'<p class="pc">{"פרק " + gem(c) if lang == "he" else f"Chapter {c}"}</p>')
        for v in range(a, z + 1):
            st = f'https://www.sefaria.org/Steinsaltz_on_{ref}.{c}.{v}?lang={lang}'
            label, tip = ("שטיינזלץ", f"ביאור שטיינזלץ לפסוק {gem(v)}, בספריא") if lang == "he" else ("Steinsaltz", f"Steinsaltz on verse {v}, on Sefaria")
            rows.append(f'<div class="v"><span class="vn">{gem(v)}</span><span class="vt" lang="he" dir="rtl">{html.escape(text[v - 1], quote=False)}</span>'
                        f'<a class="st" href="{st}" target="_blank" rel="noopener" aria-label="{tip}" title="{tip}">{label}</a></div>')
    if lang == "he":
        title, note = f'הפרק עצמו: {he} {" ו־".join(names)}', "הכפתור שליד כל פסוק פותח את ביאור שטיינזלץ בספריא."
    else:
        title, note = f'The chapter itself: {en} {" and ".join(names)}', "The button beside each verse opens Steinsaltz's explanation in English on Sefaria."
    tab = html.escape((" ו־" if lang == "he" else ", ").join(names))
    return f'<details class="perek" data-n="{tab}"><summary><span>{title}</span></summary><div class="vs"><p class="vnote">{note}</p>{"".join(rows)}</div></details>'


def chapters(h, f, lang):
    book, plan = PEREK[f]
    found = CHAPTER_HEAD.findall(h)
    if len(found) != len(plan):
        sys.exit(f"{f} ({lang}): {len(found)} chapter headings, expected {len(plan)}")
    it = iter(plan)
    return CHAPTER_HEAD.sub(lambda m: m.group(0) + perek(book, next(it), lang), h)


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
        h = "".join(chapters(self_test(render((ROOT / "content" / lang / f"{f}.md").read_text("utf-8"), lang)), f, lang) for f in files)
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
