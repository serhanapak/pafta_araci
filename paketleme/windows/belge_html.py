"""Markdown documents -> standalone HTML for the Windows setup package.

A fresh Windows has no program for ``.md`` files (it asks "How do you want to open
this file?"); every Windows opens ``.html`` in the browser. The conversion uses Qt's
own Markdown reader, already a build dependency, so the build needs no extra
package. Only the files named on the command line are read; nothing is fetched.

    python paketleme/windows/belge_html.py <source.md> <target.html> [<source.md> <target.html> ...]
"""
from __future__ import annotations

import html
import os
import re
import sys
from pathlib import Path

_STIL = """
body { font-family: "Segoe UI", system-ui, sans-serif; font-size: 15px; line-height: 1.5;
       max-width: 60rem; margin: 2rem auto; padding: 0 1.25rem; color: #1b1f24; background: #ffffff; }
h1, h2, h3 { line-height: 1.25; }
h1 { font-size: 1.7rem; border-bottom: 1px solid #d0d7de; padding-bottom: .3rem; }
h2 { font-size: 1.3rem; margin-top: 2rem; border-bottom: 1px solid #d0d7de; padding-bottom: .2rem; }
h3 { font-size: 1.1rem; margin-top: 1.5rem; }
table { border-collapse: collapse; margin: 1rem 0; }
th, td { border: 1px solid #d0d7de; padding: .35rem .6rem; vertical-align: top; text-align: left; }
th { background: #f3f5f7; }
code, pre { font-family: Consolas, "Cascadia Mono", monospace; font-size: .92em; background: #f3f5f7; }
pre { padding: .75rem; overflow-x: auto; }
blockquote { margin: 1rem 0; padding: .25rem 1rem; border-left: 4px solid #d0d7de; color: #3d444d; }
@media (prefers-color-scheme: dark) {
  body { color: #e6edf3; background: #0d1117; }
  th { background: #161b22; } code, pre { background: #161b22; }
  h1, h2, th, td, blockquote { border-color: #30363d; } blockquote { color: #9198a1; }
}
@media print { body { max-width: none; margin: 0; } }
"""


def _govde(markdown: str) -> str:
    from PySide6.QtGui import QTextDocument

    belge = QTextDocument()
    belge.setMarkdown(markdown, QTextDocument.MarkdownFeature.MarkdownDialectGitHub)
    tam = belge.toHtml()
    eslesme = re.search(r"<body[^>]*>(.*)</body>", tam, flags=re.S)
    if eslesme is None:
        raise ValueError("Qt produced no HTML body")
    govde = eslesme.group(1)
    # Qt writes its own inline fonts and margins on every block; the page style sets them.
    govde = re.sub(r' style="[^"]*"', "", govde)
    return govde.replace("<table border=\"1\" cellspacing=\"2\" cellpadding=\"0\">", "<table>")


def donustur(kaynak: Path, hedef: Path) -> None:
    metin = kaynak.read_text(encoding="utf-8")
    baslik = next((satir.lstrip("#").strip() for satir in metin.splitlines() if satir.startswith("# ")), kaynak.stem)
    sayfa = (
        "<!DOCTYPE html>\n<html>\n<head>\n<meta charset=\"utf-8\">\n"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{html.escape(baslik)}</title>\n<style>{_STIL}</style>\n</head>\n<body>\n"
        f"{_govde(metin)}\n</body>\n</html>\n"
    )
    hedef.parent.mkdir(parents=True, exist_ok=True)
    hedef.write_text(sayfa, encoding="utf-8", newline="\n")


def main(argv: list[str]) -> int:
    if len(argv) < 2 or len(argv) % 2:
        print(__doc__.strip().splitlines()[-1].strip(), file=sys.stderr)
        return 2
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtGui import QGuiApplication

    _uygulama = QGuiApplication.instance() or QGuiApplication([])
    for kaynak, hedef in zip(argv[0::2], argv[1::2]):
        donustur(Path(kaynak), Path(hedef))
        print(f"{kaynak} -> {hedef}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
