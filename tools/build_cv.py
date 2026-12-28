"""Build and validate both CV PDFs before replacing either published file.

Usage: python tools/build_cv.py [--check]
Chrome/Chromium can be selected with CHROME_BIN. Local full-character TTF fonts
preserve Polish text extraction; the audit checks reading order as well as words.
"""
import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from pypdf import PdfReader, PdfWriter

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "cv.html"
OUT_DIR = ROOT / "CV"

BUILDS = [
    {
        "lang": "pl",
        "query": "",
        "pdf": "CV_Dawid_Majewski.pdf",
        "title": "CV — Dawid Majewski",
        "subject": "CV — student informatyki II stopnia (SI i uczenie maszynowe), "
                   "wsparcie IT, narzędzia AI, bazy danych, wdrażanie systemów",
        "keywords": ("Dawid Majewski, CV, informatyka, narzędzia AI, sztuczna inteligencja, uczenie maszynowe, "
                     "machine learning, Python, SQL, Excel, Power BI, ERP, helpdesk, "
                     "infrastruktura IT, LAN/WAN, Microsoft 365, junior IT"),
        "checks": ["Wyrażam zgodę", "Doświadczenie", "Umiejętności", "Wykształcenie",
                   "dawid.majewski.it@gmail.com", "607 250 449",
                   "ERP", "Python", "Merito", "art. 6 ust. 1 lit. a RODO",
                   "CC Partners", "12.2026–obecnie", "Tabele przestawne",
                   "2025 · staż", "2023–obecnie", "2026–obecnie", "2022–2026"],
    },
    {
        "lang": "en",
        "query": "?lang=en",
        "pdf": "CV_Dawid_Majewski_EN.pdf",
        "title": "CV — Dawid Majewski",
        "subject": "CV — MSc Computer Science student (AI & Machine Learning), "
                   "IT support, AI tools, databases, systems implementation",
        "keywords": ("Dawid Majewski, CV, resume, computer science, AI tools, artificial intelligence, "
                     "machine learning, Python, SQL, Excel, Power BI, ERP, helpdesk, "
                     "IT infrastructure, LAN/WAN, Microsoft 365, junior IT"),
        "checks": ["I consent to the processing", "Professional experience", "Education",
                   "dawid.majewski.it@gmail.com", "607 250 449",
                   "ERP", "Python", "Merito", "Article 6(1)(a) GDPR",
                   "CC Partners", "Dec 2026–present", "Pivot tables",
                   "2025 · internship", "2023–present", "2026–present", "2022–2026"],
    },
]

def find_chrome():
    candidates = [os.environ.get("CHROME_BIN"), shutil.which("google-chrome"),
                  shutil.which("chromium"), shutil.which("chromium-browser"),
                  r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                  r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                  os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
                  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return candidate
    raise RuntimeError("Chrome/Chromium not found. Set CHROME_BIN to its executable.")


def render(chrome, spec, destination, profile):
    command = [chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars",
               "--user-data-dir=" + str(profile), "--force-color-profile=srgb",
               "--virtual-time-budget=10000", "--no-pdf-header-footer",
               "--print-to-pdf=" + str(destination), SRC.as_uri() + spec["query"]]
    result = subprocess.run(command, capture_output=True, text=True,
                            encoding="utf-8", errors="replace", timeout=90)
    if result.returncode or not destination.exists():
        raise RuntimeError("Chrome PDF export failed: " + result.stderr[-1500:])


def stamp(destination, spec):
    reader = PdfReader(destination)
    writer = PdfWriter()
    for page in reader.pages:
        writer.add_page(page)
    writer.add_metadata({"/Title": spec["title"], "/Author": "Dawid Majewski",
                         "/Subject": spec["subject"], "/Keywords": spec["keywords"],
                         "/Creator": "cv.html", "/Producer": "Chrome (Skia/PDF) + pypdf"})
    with destination.open("wb") as stream:
        writer.write(stream)


def audit(pdf_path, spec):
    reader = PdfReader(pdf_path)
    errors = []
    if len(reader.pages) != 1:
        errors.append(f"Expected one page, found {len(reader.pages)}")
    if not reader.pages:
        print(errors)
        return False
    page = reader.pages[0]
    if abs(float(page.mediabox.width) - 595.28) > 2 or abs(float(page.mediabox.height) - 841.89) > 2:
        errors.append("Page size must be A4")
    fonts = page.get("/Resources", {}).get("/Font", {})
    if not fonts:
        errors.append("No PDF fonts found")
    for reference in fonts.values():
        font = reference.get_object()
        if font.get("/Subtype") != "/Type0" or "/ToUnicode" not in font:
            errors.append("A font lacks the expected Type0 Unicode mapping")
    text = re.sub(r"\s+", " ", page.extract_text() or "")
    for phrase in spec["checks"]:
        if phrase.casefold() not in text.casefold():
            errors.append("Missing text: " + phrase)
    english = spec["lang"] == "en"
    # Newest first. Both internships share a title, so search onwards from the previous role.
    internship = "IT Department Intern" if english else "Stażysta, Dział IT"
    roles = [(internship, "Dec 2026" if english else "12.2026"),
             ("Procurement & Sales Coordinator" if english else "Koordynator ds. zaopatrzenia i sprzedaży", "2023"),
             (internship, "2025")]
    name_position = text.find("Dawid Majewski")
    position = name_position
    for role, date in roles:
        found = text.find(role, position + 1)
        if found < 0:
            errors.append(f"Role is missing or out of order: {role} ({date})")
            continue
        position = found
        if not position < text.find(date, position) < position + len(role) + 60:
            errors.append(f"Date is not associated with its role in reading order: {role} ({date})")
    if text[:name_position].strip():
        errors.append("Unexpected text before the candidate name")
    if re.search(r"(?:in progress|completed|w toku|ukończone)[A-Za-zĄ-Ż]", text):
        errors.append("Education date and course name are joined")
    expected = {"mailto:dawid.majewski.it@gmail.com", "tel:+48607250449",
                "https://dawidmajewskiit.pl", "https://github.com/dawidmajewskii",
                "https://www.linkedin.com/in/dawid-majewski-012080421/"}
    actual = set()
    for annotation in page.get("/Annots", []):
        action = annotation.get_object().get("/A", {})
        if action.get("/URI"):
            actual.add(str(action["/URI"]))
    expected = {url.rstrip("/") for url in expected}
    actual = {url.rstrip("/") for url in actual}
    if not expected.issubset(actual):
        errors.append("Missing contact links: " + ", ".join(sorted(expected - actual)))
    print(f"{spec['lang'].upper()}: {len(reader.pages)} page(s), {len(fonts)} fonts, {len(actual)} links")
    for error in errors:
        print("FAIL: " + error)
    print("PASS" if not errors else "FAIL")
    return not errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Audit existing PDFs without rebuilding")
    args = parser.parse_args()
    if args.check:
        results = [audit(OUT_DIR / spec["pdf"], spec) for spec in BUILDS]
        raise SystemExit(0 if all(results) else 1)
    OUT_DIR.mkdir(exist_ok=True)
    chrome = find_chrome()
    # Stage both outputs on the destination filesystem; failed builds keep old PDFs.
    with tempfile.TemporaryDirectory(prefix="cv-build-", dir=OUT_DIR) as temporary:
        staging = Path(temporary)
        results = []
        for spec in BUILDS:
            destination = staging / spec["pdf"]
            render(chrome, spec, destination, staging / ("chrome-" + spec["lang"]))
            stamp(destination, spec)
            results.append(audit(destination, spec))
        if not all(results):
            raise SystemExit("CV validation failed; published PDFs were left unchanged.")
        for spec in BUILDS:
            os.replace(staging / spec["pdf"], OUT_DIR / spec["pdf"])
    print("Both CV PDFs rebuilt and validated.")


if __name__ == "__main__":
    main()
