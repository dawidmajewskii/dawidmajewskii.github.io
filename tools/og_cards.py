"""Generate Polish and English Open Graph cards from bundled fonts and photos."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
SIZE = (1200, 630)
PAPER, INK, MUTED = "#F5F6F8", "#202A32", "#52606C"
AMBER, LINE = "#966019", "#D5DBE3"


def font(name, size):
    return ImageFont.truetype(str(ROOT / "fonts" / name), size)


def fitted(draw, text, filename, size, width):
    while size > 20:
        face = font(filename, size)
        if draw.textlength(text, font=face) <= width:
            return face
        size -= 1
    return font(filename, size)


def base():
    card = Image.new("RGB", SIZE, PAPER)
    draw = ImageDraw.Draw(card)
    draw.text((72, 56), "DAWIDMAJEWSKIIT.PL", font=font("IBMPlexMono-Medium.ttf", 23), fill=AMBER)
    draw.rectangle((0, 622, 1200, 630), fill=AMBER)
    return card, draw


def photo(card, filename, box, centering=(.5, .2)):
    x, y, width, height = box
    with Image.open(ROOT / "Img" / filename) as source:
        image = ImageOps.fit(source.convert("RGB"), (width, height), centering=centering)
    card.paste(image, (x, y))
    ImageDraw.Draw(card).rectangle((x, y, x + width, y + height), outline=LINE, width=2)


def home(english):
    card, draw = base()
    name = "Dawid Majewski"
    draw.text((72, 142), name, font=fitted(draw, name, "Bricolage-Display750.ttf", 83, 690), fill=INK)
    headline = "IT Support · AI Tools · Databases" if english else "Wsparcie IT · Narzędzia AI · Bazy danych"
    draw.text((72, 266), headline, font=fitted(draw, headline, "IBMPlexSans-SemiBold.ttf", 39, 690), fill=AMBER)
    lines = (["IT internship, SQL and customer service.", "I want to work in IT consulting", "and systems implementation."] if english else
             ["Staż w dziale IT, SQL i obsługa klientów.", "Chcę pracować w konsultingu IT", "i przy wdrażaniu systemów."])
    for index, line in enumerate(lines):
        draw.text((72, 348 + index * 40), line, font=fitted(draw, line, "IBMPlexSans-Regular.ttf", 28, 690), fill=MUTED)
    draw.text((72, 530), "AI · SQL · EXCEL · MICROSOFT 365", font=font("IBMPlexMono-Medium.ttf", 24), fill=MUTED)
    photo(card, "dm-portrait-672.jpg", (824, 108, 300, 400))
    return card


def project(english):
    card, draw = base()
    lines = ["Playing-card recognition", "on Raspberry Pi 4"] if english else ["Rozpoznawanie kart do gry", "na Raspberry Pi 4"]
    for index, line in enumerate(lines):
        draw.text((72, 142 + index * 68), line, font=fitted(draw, line, "Bricolage-Head650.ttf", 52, 640), fill=INK)
    description = ["University team project", "YOLOv8n, works offline", "Recognises cards and says their names"] if english else ["Projekt zespołowy na studiach", "YOLOv8n, działa bez internetu", "Rozpoznaje karty i podaje ich nazwy"]
    for index, line in enumerate(description):
        draw.text((72, 326 + index * 42), line, font=fitted(draw, line, "IBMPlexSans-Regular.ttf", 28, 640), fill=MUTED)
    metric = "Test result: 52 of 52 cards" if english else "Wynik testu: 52 z 52 kart"
    draw.text((72, 526), metric, font=fitted(draw, metric, "IBMPlexMono-Medium.ttf", 25, 640), fill=AMBER)
    photo(card, "hardware.jpg", (770, 0, 430, 622), centering=(.5, .5))
    return card


def main():
    for english in (False, True):
        suffix = "-en" if english else ""
        for name, make in (("home", home), ("karty", project)):
            destination = ROOT / "Img" / f"og-{name}{suffix}.jpg"
            make(english).save(destination, quality=90, optimize=True, progressive=True)
            print(destination.name, destination.stat().st_size)


if __name__ == "__main__":
    main()
