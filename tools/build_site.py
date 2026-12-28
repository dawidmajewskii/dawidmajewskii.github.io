"""Generate English pages from the Polish HTML and its data-en translations.

Run after editing index.html or karty.html. English pages contain their translated
content on first load; they do not depend on JavaScript or browser storage.
"""
from html import escape
from html.parser import HTMLParser
from pathlib import Path
import argparse
import sys
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
VOID = set("area base br col embed hr img input link meta param source track wbr".split())
METADATA = {
    "index.html": (
        "Dawid Majewski — IT Support & Databases",
        "Computer science master's student and IT department intern. AI tools, SQL, Excel and customer service. Interested in IT consulting and systems implementation.",
        "https://dawidmajewskiit.pl/en/",
    ),
    "karty.html": (
        "Playing-card recognition — Dawid Majewski",
        "A Raspberry Pi 4 device that recognises playing cards and says their names in Polish. It recognised all 52 cards in a test. A six-person university project.",
        "https://dawidmajewskiit.pl/en/karty.html",
    ),
}


class EnglishPage(HTMLParser):
    def __init__(self, source, filename):
        super().__init__(convert_charrefs=False)
        self.source, self.filename = source, filename
        self.offsets = [0]
        for line in source.splitlines(keepends=True):
            self.offsets.append(self.offsets[-1] + len(line))
        self.stack, self.edits = [], []

    def position(self):
        line, column = self.getpos()
        return self.offsets[line - 1] + column

    def handle_starttag(self, tag, attrs):
        start = self.position()
        end = start + len(self.get_starttag_text())
        values = dict(attrs)
        translation = values.get("data-en")
        if translation is not None and any(item[2] is not None for item in self.stack):
            raise ValueError("Nested data-en elements cannot be translated safely")
        title, description, canonical = METADATA[self.filename]
        result = {key: value for key, value in attrs if not key.startswith("data-en")}
        for key, value in attrs:
            if key.startswith("data-en-"):
                target = "aria-label" if key == "data-en-aria" else key[8:]
                result[target] = value
        if tag == "html":
            result["lang"] = "en"
        if tag == "meta":
            key = values.get("property", values.get("name"))
            if key in ("description", "og:description"):
                result["content"] = description
            elif key == "og:title":
                result["content"] = title
            elif key == "og:url":
                result["content"] = canonical
            elif key == "og:locale":
                result["content"] = "en_GB"
        if tag == "link" and values.get("rel") == "canonical":
            result["href"] = canonical
        for key in ("href", "src", "poster"):
            url = result.get(key)
            if not url or url.startswith(("#", "/")) or urlsplit(url).scheme:
                continue
            clean = url.removeprefix("./")
            if key == "href" and clean in ("index.html", "karty.html"):
                result[key] = "./" if clean == "index.html" else "./karty.html"
            else:
                result[key] = "../" + clean
        if "srcset" in result:
            result["srcset"] = ", ".join("../" + part.strip().removeprefix("./") for part in result["srcset"].split(","))
        if values.get("id") == "langBtn":
            result.update(href="../" if self.filename == "index.html" else "../karty.html",
                          hreflang="pl", **{"aria-label": "Read this page in Polish"})
        if tag == "track":
            result.pop("default", None)
            if result.get("srclang") == "en":
                result["default"] = None
        attributes = "".join(" " + key + ("" if value is None else '="' + escape(value, quote=True) + '"') for key, value in result.items())
        closing = " />" if self.get_starttag_text().rstrip().endswith("/>") else ">"
        self.edits.append((start, end, "<" + tag + attributes + closing))
        if tag not in VOID:
            self.stack.append((tag, end, title if tag == "title" else translation))

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                _, start, translation = self.stack[i]
                if translation is not None:
                    end = self.position()
                    self.edits = [edit for edit in self.edits if not (start <= edit[0] < end)]
                    self.edits.append((start, end, translation))
                self.stack = self.stack[:i]
                break

    def render(self):
        self.feed(self.source)
        output = self.source
        for start, end, replacement in sorted(self.edits, reverse=True):
            output = output[:start] + replacement + output[end:]
        return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail if generated pages are outdated")
    args = parser.parse_args()
    stale = []
    for filename in METADATA:
        source = (ROOT / filename).read_text(encoding="utf-8")
        output = EnglishPage(source, filename).render()
        destination = ROOT / "en" / filename
        if args.check:
            if not destination.exists() or destination.read_text(encoding="utf-8") != output:
                stale.append(str(destination.relative_to(ROOT)))
        else:
            destination.parent.mkdir(exist_ok=True)
            destination.write_text(output, encoding="utf-8", newline="\n")
    if stale:
        sys.exit("Regenerate English pages: python tools/build_site.py (" + ", ".join(stale) + ")")
    print("English pages are current." if args.check else "English pages generated.")


if __name__ == "__main__":
    main()
