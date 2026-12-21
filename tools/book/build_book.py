#!/usr/bin/env python3
"""Build the novel as EPUB and print-ready PDF.

Usage (from the Studio folder):
    python3 tools/book/build_book.py            # Farsi + English, EPUB + PDF
    python3 tools/book/build_book.py fa         # Farsi only
    python3 tools/book/build_book.py en --epub  # English EPUB only

Needs: pandoc (3.x). For PDF also: pip install weasyprint
"""
import re, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]          # Studio/
TOOLS = Path(__file__).resolve().parent
STORY = ROOT / "stories" / "babylon-539" / "04-manuscript"
OUT = STORY / "book"
AUTHOR = STORY.parent / "00-author"
COVERS = {"fa": "Farsi_cover.jpg", "en": "English_Cover.jpg"}   # put them in 00-author/

META = {
    "fa": dict(title="هفده روز", subtitle="رمان", author="مهرداد",
               lang="fa-IR", dir="rtl", toc="فهرست", digits="persian",
               notes_heads=("پانویس‌ها",)),
    "en": dict(title="Seventeen Days", subtitle="A Novel", author="Mehrdad",
               lang="en-GB", dir="ltr", toc="Contents", digits="decimal",
               notes_heads=("Notes", "Footnotes")),
}


def prep_chapter(text: str, n: int, notes_heads) -> str:
    # 1. merge "# Chapter One" + "## Title" into one H1 so the TOC shows both
    text = re.sub(r"^# (.+)\n+## (.+)$",
                  lambda m: f"# {m.group(1)}[ · ]{{.sep}}[{m.group(2)}]{{.ch-title}}",
                  text, count=1, flags=re.M)
    # 2. drop the manual notes heading + its intro line (pandoc builds the notes)
    lines, out, skip = text.split("\n"), [], False
    for ln in lines:
        if any(ln.strip() == f"## {h}" for h in notes_heads):
            skip = True
            if out and out[-1].strip() == "---":
                out.pop()
            continue
        if skip and ln.startswith("[^"):
            skip = False
        if not skip:
            out.append(ln)
    text = "\n".join(out)
    # 3. unique footnote labels per chapter
    text = re.sub(r"\[\^([^\]\s]+)\]", lambda m: f"[^c{n}-{m.group(1)}]", text)
    return text + "\n\n"


def collect(lang: str, tmp: Path):
    src = STORY / lang
    files = []
    front = src / "00-front.md"
    if front.exists():
        (tmp / "000-front.md").write_text(front.read_text() + "\n\n")
        files.append(tmp / "000-front.md")
    for f in sorted(src.glob("ch[0-9][0-9].md")):
        n = int(f.stem[2:])
        p = tmp / f"{n:03d}-ch.md"
        p.write_text(prep_chapter(f.read_text(), n, META[lang]["notes_heads"]))
        files.append(p)
    back = src / "99-back.md"
    if back.exists():
        (tmp / "999-back.md").write_text(back.read_text() + "\n\n")
        files.append(tmp / "999-back.md")
    return files


def write_meta(lang: str, tmp: Path) -> Path:
    m = META[lang]
    p = tmp / "meta.yaml"
    p.write_text(
        "---\n"
        f'title: "{m["title"]}"\nsubtitle: "{m["subtitle"]}"\n'
        f'author: "{m["author"]}"\nlang: {m["lang"]}\ndir: {m["dir"]}\n'
        f'toc-title: "{m["toc"]}"\n'
        + ("page-progression-direction: rtl\n" if m["dir"] == "rtl" else "")
        + "---\n")
    return p


def css_bundle(lang: str, tmp: Path, print_: bool) -> Path:
    parts = [TOOLS / f"fonts-{lang}.css", TOOLS / "book-common.css",
             TOOLS / f"book-{lang}.css"]
    css = "\n".join(p.read_text() for p in parts)
    if print_:
        pr = (TOOLS / "print.css").read_text()
        pr = pr.replace("var(--digits)", META[lang]["digits"])
        pr = pr.replace("var(--toc-title)", f'"{META[lang]["toc"]}"')
        css += "\n" + pr
        css = css.replace("../fonts/", (TOOLS / "fonts").as_uri() + "/")
    p = tmp / ("print.css" if print_ else "book.css")
    p.write_text(css)
    return p


def fonts(lang):
    d = TOOLS / "fonts"
    return sorted(d.glob("Vazirmatn-*.ttf")) if lang == "fa" else sorted(d.glob("eb-garamond-*.woff"))


def cover_path(lang: str):
    p = AUTHOR / COVERS[lang]
    return p if p.exists() else None


def cover_html(lang: str, tmp: Path):
    """Full-bleed cover page for the PDF (the cover art already carries the title)."""
    c = cover_path(lang)
    if not c:
        return []
    h = tmp / "cover.html"
    h.write_text(f'<div class="cover-page"><img src="{c.as_uri()}" alt=""></div>\n')
    return ["--include-before-body", str(h)]


def build(lang: str, do_epub=True, do_pdf=True):
    OUT.mkdir(parents=True, exist_ok=True)
    name = "hefdah-rooz" if lang == "fa" else "seventeen-days"
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        files = [str(f) for f in collect(lang, tmp)]
        meta = str(write_meta(lang, tmp))
        common = ["--from", "markdown", "--metadata-file", meta, "--toc", "--toc-depth=1"]
        if do_epub:
            css = css_bundle(lang, tmp, False)
            cmd = ["pandoc", *files, *common, "--to", "epub3", "--split-level=1",
                   "--css", str(css), "-o", str(OUT / f"{name}.epub")]
            if cover_path(lang):
                cmd += ["--epub-cover-image", str(cover_path(lang))]
            for f in fonts(lang):
                cmd += ["--epub-embed-font", str(f)]
            subprocess.run(cmd, check=True)
            print("✓", OUT / f"{name}.epub")
        if do_pdf:
            css = css_bundle(lang, tmp, True)
            html = tmp / "book.html"
            subprocess.run(["pandoc", *files, *common, "--to", "html5", "--standalone",
                            "--section-divs", "--reference-location=section",
                            "--css", str(css), *cover_html(lang, tmp), "-o", str(html)], check=True)
            try:
                from weasyprint import HTML
            except ImportError:
                sys.exit("PDF needs WeasyPrint:  pip install weasyprint")
            HTML(str(html)).write_pdf(str(OUT / f"{name}.pdf"))
            print("✓", OUT / f"{name}.pdf")


if __name__ == "__main__":
    args = sys.argv[1:]
    langs = [a for a in args if a in META] or ["fa", "en"]
    only_epub, only_pdf = "--epub" in args, "--pdf" in args
    for lg in langs:
        build(lg, do_epub=not only_pdf, do_pdf=not only_epub)
