# tanach-bagrut

A study guide for the Israeli Tanach bagrut (5 units), in Hebrew and English.

- `content/he`, `content/en`: the text, one Markdown file per section
- `template.html`: page layout and styles
- `build.py`: builds `index.html`

To change the text, edit both language files and run:

    pip install markdown-it-py
    python build.py

`[5]` marks material for 5-unit students only. `(העמקה)` / `(Enrichment)` marks optional material.
