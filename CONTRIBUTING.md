# Praca nad portfolio

## Zakres zmian

Zachowuj statyczną, jasną stylistykę i zgodność treści PL/EN. Nie dodawaj wyników,
umiejętności ani efektów zawodowych bez potwierdzenia. Nie publikuj kodu, projektów
graficznych ani dokumentów pracodawcy, których nie wolno udostępniać.

Pracuj na lokalnej kopii. Commit, push i publikacja są osobnymi czynnościami;
nie wynikają automatycznie z prośby o poprawki lokalne.

## Zmiany i komentarze

- Jeden commit powinien opisywać spójną zmianę, np. „Popraw kolejność dat w CV”.
- W opisie większej zmiany podaj powód oraz wykonane sprawdzenia.
- Komentarz wyjaśnia ograniczenie lub decyzję; historię zmian opisuje Git.
- Generowane strony `en/` aktualizuj przez `python tools/build_site.py`.
- Sprawdź stronę na komputerze i telefonie, klawiaturą oraz w obu językach.
- Po zmianie CV wygeneruj obie wersje, obejrzyj PDF-y i sprawdź odczyt tekstu.
- Przy zmianie filmu przygotuj zweryfikowane napisy na podstawie nagrania;
  nie dopasowuj fikcyjnych komunikatów ani czasów. Opis pod filmem nie zastępuje
  pełnej transkrypcji jego ścieżki dźwiękowej.

## Ustawienia GitHub przy przyszłej publikacji

Te ustawienia nie są zmieniane przez pliki projektu:

1. Utwórz regułę dla `main` i wymagaj pull requestu.
2. Wymagaj kontroli `static-and-cv` z workflow `Portfolio quality`.
3. Zablokuj force push i usuwanie gałęzi głównej; ogranicz możliwość pomijania reguł.
4. Jeśli wdrożenie ma czekać na testy również przy bezpośrednim pushu,
   skonfiguruj osobny workflow Pages zależny od kontroli jakości.

## Historia

Nie przepisuj historii dla kosmetycznych zmian opisów ani wykresu aktywności.
