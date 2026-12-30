# tanach-bagrut

A study guide for the Israeli Tanach bagrut (5 units), in Hebrew and English.

- `content/he`, `content/en`: the text, one Markdown file per section
- `template.html`: page layout and styles
- `build.py`: builds `index.html`

To change the text, edit both language files and run:

    pip install markdown-it-py
    python build.py

`[5]` marks material for 5-unit students only. `(העמקה)` / `(Enrichment)` marks optional material.

## Chapters and commentaries

- `content/verses.json` holds the verses (Sefaria, "Tanach with Nikkud", public domain), with Hashem's name written as ה׳. `PEREK` in `build.py` says which verses open under each chapter heading.
- The reader picks commentaries, which load live from Sefaria's API. The list is `MEF` in `template.html`; add a line there to offer another one.
- The Steinsaltz Tanakh is copyrighted (Steinsaltz Center), so it is not offered.
- A commentary link in the Markdown looks like `[רש"י](sefaria:Rashi_on_Genesis.12.5)`. The build turns it into a Sefaria address in the page's language.

## Split view

From 768px wide the page shows the notes and the chapter side by side, each with an on/off button in the top bar. The chapter pane copies the verses from the `perek` block of the chapter the notes have reached. On phones the `perek` blocks open inside the notes instead.
