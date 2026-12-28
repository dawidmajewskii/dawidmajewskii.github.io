# Dawid Majewski — portfolio

Statyczne portfolio w języku polskim i angielskim: doświadczenie, umiejętności,
opis projektu rozpoznawania kart na Raspberry Pi oraz CV do pobrania.

## Uruchomienie lokalne

Wymagane: Python 3.13 oraz Node.js 22 do kontroli składni JavaScript.
Do generowania PDF potrzebny jest Google Chrome lub Chromium.

```powershell
python -m pip install -r requirements.txt
python tools/build_site.py
python -m http.server 8765 --bind 127.0.0.1
```

Otwórz `http://127.0.0.1:8765/`. Serwer działa tylko na interfejsie lokalnym.
Samo uruchomienie tych poleceń nie publikuje strony.

## Struktura i decyzje

- `index.html`, `karty.html` — źródła PL z tłumaczeniami w `data-en`.
- `en/` — generowane strony angielskie; edytuj źródła PL i uruchom generator.
- `assets/` — style stron, wspólne kontrolki, nawigacja i obsługa dźwięku.
- `cv.html` — źródło obu CV, wyłączone z indeksowania.
- `CV/` — gotowe, sprawdzone pliki PDF.
- `fonts/` — lokalne TTF do PDF oraz WOFF2 do stron; licencje OFL są obok fontów.
- `tools/` — generowanie materiałów i kontrole jakości.

Strona nie wymaga frameworka, serwera aplikacyjnego ani zewnętrznych fontów.
Wersje językowe mają własne adresy, treść i metadane dostępne bez JavaScriptu.
Stare linki `?lang=en` są przekierowywane lokalnym skryptem do `/en/`.
Film jest ładowany na żądanie i zachowuje pełne proporcje obrazu.

## Aktualizowanie materiałów

```powershell
python tools/build_site.py
python tools/build_cv.py
python tools/og_cards.py
```

`build_cv.py` przygotowuje oba PDF-y w katalogu tymczasowym. Dopiero po udanych
kontrolach zastępuje gotowe pliki. `CHROME_BIN` pozwala podać ścieżkę do Chrome.
Kontrola obejmuje jedną stronę A4, polskie znaki, mapowanie Unicode, odnośniki
kontaktowe i kolejność stanowisk oraz dat. Nie gwarantuje zgodności z każdym ATS;
po zmianie treści należy również obejrzeć wydruk obu wersji.

Fonty WOFF2 odtwarza `python tools/build_fonts.py`. Opcjonalny skrypt
`portrait_prep.py --source ŚCIEŻKA` wymaga prywatnego oryginału zdjęcia, którego
celowo nie trzeba posiadać do uruchomienia strony ani przebudowy CV.

## Kontrole przed publikacją

```powershell
python tools/build_site.py --check
python tools/check_site.py
python tools/build_cv.py --check
git diff --check
```

Workflow `Portfolio quality` wykonuje te kontrole na GitHubie i dodatkowo buduje CV.
Nie publikuje strony. Przy obecnym wdrożeniu Pages z gałęzi samo dodanie workflow
nie blokuje publikacji po pushu. Wymaganie kontroli przed scaleniem trzeba osobno
ustawić w regułach repozytorium. Szczegóły: [CONTRIBUTING.md](CONTRIBUTING.md).

## Rzetelność treści

Strona projektu z kartami to opis pracy zespołu, a nie niezależny benchmark.
Wynik testu na całej talii (52 z 52 kart) pochodzi od zespołu projektu.
Pewność detekcji nie oznacza odsetka poprawnych odpowiedzi. Surowe logi, wagi
modelu oraz protokół pomiaru FPS nie są publikowane w tym repozytorium.
Wykres przedstawia wybrane wartości istniejącego opisu projektu. Dane źródłowe:
[Roboflow v4](https://universe.roboflow.com/augmented-startups/playing-cards-ow27d/dataset/4).
Publiczna wersja v4 podaje 24 240 obrazów, a opis eksportu projektu 24 233;
przyczyna różnicy nie jest udokumentowana.

Opis praktyk rozróżnia projekt graficzny strony od aplikacji faktycznie użytej
w firmie. Narzędzia AI były wykorzystywane przy tworzeniu stron i aplikacji.
Nie udostępnia się materiałów firmowych ani nie dopisuje niepotwierdzonych efektów.

## Otwarte kwestie wymagające materiałów źródłowych

Nagranie ma opis tekstowy procesu, ale nie ma zweryfikowanej transkrypcji ani
zsynchronizowanych napisów. Do ich przygotowania potrzebny jest odsłuch i korekta
rzeczywistych komunikatów. Nie należy deklarować pełnej zgodności z WCAG na podstawie
samego opisu procesu. Źródłowy kod urządzenia i logi pomiarów pozwolą również
potwierdzić szczegóły wariantów pipeline'u i warunki raportowanych wyników.

## Prawa do materiałów

Fonty mają własne pliki licencyjne `fonts/OFL-*.txt`. Repozytorium zawiera także
osobiste CV, portret i materiały projektu zespołowego. W tym porządkowaniu nie
nadano im nowej, ogólnej licencji na ponowne wykorzystanie.
