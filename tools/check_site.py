"""Check static pages, local links, translations, assets and script syntax."""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
import re
import shutil
import subprocess
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent
PAGES = [ROOT / name for name in ("index.html", "karty.html", "en/index.html", "en/karty.html", "cv.html", "404.html")]
VOID = set("area base br col embed hr img input link meta param source track wbr".split())


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.path, self.tags, self.errors, self.stack = path, [], [], []
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        line = self.getpos()[0]
        keys = [key for key, _ in attrs]
        if len(keys) != len(set(keys)):
            self.errors.append(f"Line {line}: duplicate attributes on {tag}")
        self.tags.append((tag, dict(attrs), line))
        if tag not in VOID:
            self.stack.append((tag, line))

    def handle_endtag(self, tag):
        if self.stack and self.stack[-1][0] == tag:
            self.stack.pop()
        else:
            self.errors.append(f"Line {self.getpos()[0]}: unexpected closing tag {tag}")

    @property
    def ids(self):
        return [attrs["id"] for _, attrs, _ in self.tags if "id" in attrs]


def main():
    errors = []
    pages = {path.resolve(): Page(path) for path in PAGES}
    for path, page in pages.items():
        prefix = str(path.relative_to(ROOT))
        errors.extend(prefix + ": " + error for error in page.errors)
        if page.stack:
            errors.append(f"{prefix}: unclosed elements {page.stack}")
        duplicates = [key for key, count in Counter(page.ids).items() if count > 1]
        if duplicates:
            errors.append(f"{prefix}: duplicate IDs {duplicates}")
        for tag, attrs, line in page.tags:
            if tag == "img" and "alt" not in attrs:
                errors.append(f"{prefix}:{line}: missing image alternative")
            if path.parent.name == "en" and any(key.startswith("data-en") for key in attrs):
                errors.append(f"{prefix}:{line}: unresolved translation")
            urls = [attrs[key] for key in ("src", "href", "poster") if attrs.get(key)]
            urls += [part.strip().split()[0] for part in attrs.get("srcset", "").split(",") if part.strip()]
            for url in urls:
                parts = urlsplit(url)
                if parts.scheme or parts.netloc:
                    continue
                target = (ROOT / unquote(parts.path).lstrip("/") if parts.path.startswith("/")
                          else path.parent / unquote(parts.path)) if parts.path else path
                if target.is_dir():
                    target /= "index.html"
                target = target.resolve()
                if not target.is_file():
                    errors.append(f"{prefix}:{line}: missing file {url}")
                elif parts.fragment and target in pages and parts.fragment not in pages[target].ids:
                    errors.append(f"{prefix}:{line}: missing anchor {url}")
        if path.name != "cv.html":
            headings = [attrs for tag, attrs, _ in page.tags if tag == "h1"]
            if len(headings) != 1:
                errors.append(f"{prefix}: expected one h1")
        if path.name in ("index.html", "karty.html"):
            english = path.parent.name == "en"
            expected_lang = "en" if english else "pl"
            if not any(tag == "html" and attrs.get("lang") == expected_lang for tag, attrs, _ in page.tags):
                errors.append(f"{prefix}: wrong document language")
            canonical = [attrs.get("href") for tag, attrs, _ in page.tags if tag == "link" and attrs.get("rel") == "canonical"]
            expected = "https://dawidmajewskiit.pl/" + ("en/" if english else "") + ("karty.html" if path.name == "karty.html" else "")
            if canonical != [expected]:
                errors.append(f"{prefix}: incorrect canonical {canonical}")
            if not any(tag == "a" and attrs.get("href") == "#main" for tag, attrs, _ in page.tags):
                errors.append(f"{prefix}: missing skip link")
    for css in (ROOT / "assets").glob("*.css"):
        for url in re.findall(r"url\(['\"]?([^)'\"]+)", css.read_text(encoding="utf-8")):
            if not urlsplit(url).scheme and not (css.parent / url).is_file():
                errors.append(f"{css.name}: missing CSS resource {url}")
    for script in (ROOT / "tools").glob("*.py"):
        compile(script.read_text(encoding="utf-8"), str(script), "exec")
    node = shutil.which("node")
    if not node:
        errors.append("Node.js is required for JavaScript syntax checks")
    else:
        for script in (ROOT / "assets").glob("*.js"):
            result = subprocess.run([node, "--check", str(script)], capture_output=True, text=True)
            if result.returncode:
                errors.append(result.stderr)
    for error in errors:
        print("FAIL: " + error)
    if errors:
        sys.exit(1)
    print(f"PASS: {len(pages)} HTML pages, local links, metadata, resources and script syntax")


if __name__ == "__main__":
    main()
