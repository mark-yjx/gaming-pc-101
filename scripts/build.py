"""Build the self-contained guide using only the Python standard library."""

import argparse
import base64
import os
import re
import tempfile
from html import escape
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
ASSETS = ROOT / "assets"
MIME = {
    ".jpg": "image/jpeg",
    ".png": "image/png",
    ".gif": "image/gif",
    ".webp": "image/webp",
}
ASSET_ATTR = re.compile(r'(?P<attr>\b(?:src|srcset|href))="(?P<path>assets/[^"]+)"')


class PageCheck(HTMLParser):
    """Validate local navigation, accessible control references and offline media."""

    def __init__(self):
        super().__init__()
        self.ids = set()
        self.targets = set()
        self.errors = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            ident = attrs["id"]
            if ident in self.ids:
                self.errors.append(f"duplicate id: {ident}")
            self.ids.add(ident)
        href = attrs.get("href", "")
        if href.startswith("#"):
            self.targets.add(href[1:])
        elif tag == "a" and not href.startswith(("https://", "data:image/gif;base64,")):
            self.errors.append(f"unexpected link: {href}")
        for key in ("aria-controls", "aria-labelledby", "aria-describedby", "for"):
            self.targets.update(attrs.get(key, "").split())
        for key in ("src", "srcset"):
            if key in attrs and not attrs[key].startswith("data:image/"):
                self.errors.append(f"external or missing {tag} {key}")
        if tag == "img" and "alt" not in attrs:
            self.errors.append("image without alt")


def render():
    template = (SRC / "layout.html").read_text(encoding="utf-8")
    chapters = []
    nav = []
    for number, path in enumerate(sorted((SRC / "chapters").glob("*.html")), 1):
        chapter = path.read_text(encoding="utf-8").strip()
        match = re.match(
            r'<section class="chapter" id="([\w-]+)" data-nav="([^"]+)"', chapter
        )
        if not match or chapter.count("@@NUMBER@@") != 1:
            raise ValueError(f"{path.name}: chapter header or number missing")
        ident, label = match.groups()
        if path.stem != f"{number:02d}-{ident}":
            raise ValueError(
                f"{path.name}: chapter number or id does not match filename"
            )
        chapter = chapter.replace(match[0], f'<section class="chapter" id="{ident}"', 1)
        chapters.append(chapter.replace("@@NUMBER@@", f"{number:02d}"))
        nav.append(
            f'      <li><a href="#{ident}"><span class="n" aria-hidden="true">{number:02d}</span><span>{escape(label)}</span></a></li>'
        )

    parts = {
        "STYLE": (SRC / "style.css").read_text(encoding="utf-8").rstrip(),
        "SCRIPT": (SRC / "guide.js").read_text(encoding="utf-8").rstrip(),
        "MIT": escape(
            (ROOT / "licenses" / "MIT.txt").read_text(encoding="utf-8").strip()
        ),
        "CHAPTERS": "\n\n".join(chapters),
        "NAV": "\n".join(nav),
    }
    for key, value in parts.items():
        marker = f"@@{key}@@"
        if template.count(marker) != 1:
            raise ValueError(f"expected one {marker}")
        template = template.replace(marker, value)

    def embed(match):
        path = (ROOT / match["path"]).resolve()
        if ASSETS not in path.parents or path.suffix not in MIME:
            raise ValueError(f"invalid asset: {match['path']}")
        data = base64.b64encode(path.read_bytes()).decode("ascii")
        return f'{match["attr"]}="data:{MIME[path.suffix]};base64,{data}"'

    page = ASSET_ATTR.sub(embed, template)
    if re.search(r"@@[A-Z_]+@@", page):
        raise ValueError("unexpanded template marker")
    check = PageCheck()
    check.feed(page)
    check.close()
    check.errors.extend(
        f"missing target: {name}" for name in sorted(check.targets - check.ids)
    )
    if check.errors:
        raise ValueError("\n".join(check.errors))
    return page.encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="compare the checked-in index.html with the sources",
    )
    args = parser.parse_args()
    output = ROOT / "index.html"
    data = render()
    if args.check:
        if not output.is_file() or output.read_bytes() != data:
            parser.exit(
                1, "index.html differs from source. Run python3 scripts/build.py\n"
            )
        print(
            "OK: index.html matches source, local targets and offline resources checked."
        )
        return
    with tempfile.NamedTemporaryFile(dir=ROOT, delete=False) as handle:
        pending = Path(handle.name)
        handle.write(data)
    try:
        pending.chmod(0o644)
        os.replace(pending, output)
    finally:
        if pending.exists():
            pending.unlink()
    print(f"Wrote {output.name} ({len(data):,} bytes)")


if __name__ == "__main__":
    main()
