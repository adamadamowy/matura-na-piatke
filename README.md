# Matura na piątkę

Aplikacja na telefon do nauki do matury z trzech przedmiotów. Na starcie wybierasz przedmiot:

- **Polski:** opracowania 34 lektur (streszczenie, bohaterowie, motywy, pojęcia, konteksty), epoki, środki językowe, notatka i wypracowanie krok po kroku, krótkie pytania oraz zadania z arkuszy 2023–2026.
- **Matematyka:** zadania z matury podstawowej 2023–2026, rozwiązania krok po kroku, ściąga wzorów, poziomy trudności.
- **Angielski:** podstawa, rozszerzenie i matura dwujęzyczna osobno, krótkie zadania, zadania z arkuszy 2023–2026, tematy wypowiedzi pisemnych, ściągi.

W każdym przedmiocie są też **fiszki** (razem 826 kart): stukasz, żeby odwrócić, i przesuwasz w prawo „umiem” albo w lewo „jeszcze nie”.

Do tego powtórki rozłożone w czasie, pojedynki ze znajomymi przez link, wspólny streak i własna postać. Działa bez internetu.

**Aplikacja:** https://adamadamowy.github.io/matura-na-piatke/

**Instalacja na iPhonie:** otwórz link w Safari → Udostępnij → „Do ekranu początkowego”.

Treść zadań i klucze: arkusze CKE, pobrane z [arkusze.pl](https://arkusze.pl). Pominięte są zadania ze słuchu i te, które wymagają obrazu. Opracowania lektur, krótkie ćwiczenia, plany wypracowań i wyjaśnienia: opracowanie własne z pomocą Claude. To nie jest oficjalna aplikacja CKE.

Statystyki: aplikacja anonimowo liczy otwarcia i używane działy w [GoatCounter](https://www.goatcounter.com). Nie wysyła imion, odpowiedzi ani wypracowań. Można to wyłączyć w Profilu.

## Dla rozwijających

Gotowa strona leży w głównym folderze, źródła w `zrodla/`:

- `build_questions.py` tworzy `questions.json` (matematyka),
- `build_polski.py <folder>` tworzy `polski.json` z plików `lektury_*.txt` i `polski_dane.py`,
- `build_angielski.py <folder>` tworzy `angielski.json` z `angielski_dane.py` i `slowka.txt` (fiszki),
- `build_iphone.py <katex/dist> <fonty> .` składa wersję instalowaną. Uruchom go po każdej zmianie.

`<folder>` to arkusze i klucze z arkusze.pl zamienione na tekst (`pdftotext -layout`).
